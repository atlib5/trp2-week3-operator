"""Relay loop, adapted from the Week 2 harness: next -> ack -> handle -> reply."""
import logging
import threading
from concurrent.futures import ThreadPoolExecutor

log = logging.getLogger("relay")
DEFAULT_RELAY_URL = "https://simhours.10academy.org/api/mcp/relay"


class RelayWorker:
    def __init__(self, mcp, door, pollers: int = 2, workers: int = 8):
        self.mcp, self.door, self.pollers = mcp, door, pollers
        self.pool = ThreadPoolExecutor(max_workers=workers)
        self._seen: set[str] = set()
        self._seen_lock = threading.Lock()
        self.halt = threading.Event()

    def handle(self, item: dict) -> dict:
        kind = item.get("kind")
        if kind in ("health", "probe"):
            return self.door.describe()
        if kind == "call":
            return self.door.call(item.get("tool") or "", item.get("args") or {})
        if kind == "webhook":      # a notice from the world; events that need work arrive as deliver calls
            log.info("webhook fields: %s body: %s", sorted(item), str(item.get("body") or item.get("payload"))[:300])
            return {"ok": True}
        raise ValueError(f"unknown item kind: {kind}")

    def process(self, item: dict) -> None:
        mid = item["message_id"]
        try:
            reply = {"message_id": mid, "output": self.handle(item)}
        except Exception as e:
            log.exception("handler failed for %s", mid)
            reply = {"message_id": mid, "error": {"code": "handler_error", "message": str(e)[:200]}}
        for attempt in range(8):
            try:
                self.mcp.tool("endpoint_reply", reply)
                log.info("replied kind=%s tool=%s", item.get("kind"), item.get("tool"))
                return
            except Exception as e:
                log.warning("reply attempt %d failed: %s", attempt + 1, type(e).__name__)
                self.halt.wait(min(0.5 * 2 ** attempt, 8))
        log.error("gave up replying to %s", mid)

    def poll_once(self) -> None:
        res = self.mcp.tool("endpoint_inbox_next", {"wait_s": 15})
        item = res.get("item") if isinstance(res, dict) else None
        if not item:
            return
        mid = item["message_id"]
        try:
            self.mcp.tool("endpoint_inbox_ack", {"message_id": mid})
        except Exception as e:
            log.warning("ack failed: %s", type(e).__name__)
        with self._seen_lock:
            if mid in self._seen:
                return
            self._seen.add(mid)
        self.pool.submit(self.process, item)

    def _loop(self) -> None:
        wait = 1
        while not self.halt.is_set():
            try:
                self.poll_once()
                wait = 1
            except Exception as e:
                log.warning("relay poll failed (%s); retrying in %ss", type(e).__name__, wait)
                self.halt.wait(wait)
                wait = min(wait * 2, 15)

    def run_forever(self) -> None:
        self.mcp.start()
        log.info("relay connected; press Check health in Sim Hours")
        for _ in range(self.pollers):
            threading.Thread(target=self._loop, daemon=True).start()
        try:
            while not self.halt.wait(1):
                pass
        except KeyboardInterrupt:
            self.halt.set()
