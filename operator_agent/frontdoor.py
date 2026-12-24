"""The five tools of operator@1.0.0."""
import json
import logging
import os
import threading
from collections import defaultdict
from pathlib import Path

from .gate import Gate
from .mcp import McpClient
from .store import Store

log = logging.getLogger("operator")
VERSION = "0.1.0"


def _default_tools(url: str, token: str) -> list:
    c = McpClient(url, token, timeout=20)
    c.start()
    return c.list_tools()


class FrontDoor:
    def __init__(self, data_dir: str = "data", list_world_tools=_default_tools, handler=None):
        self.dir = Path(data_dir)
        self.store = Store(str(self.dir / "operator.db"))
        self.gate = Gate(self.store)
        self.list_world_tools = list_world_tools
        self.handler = handler               # the agents plug in here: handler(event, door) -> summary
        self._keys = defaultdict(threading.Lock)
        self._in_flight: set[str] = set()

    def _once(self, tool: str, key: str, make):
        """Same key -> first answer, also when the retry arrives while the first is still running."""
        if tool != "start_session":          # ids are only unique within one run
            key = f"{self.gate.run_id()}:{key}"
        with self._keys[(tool, key)]:
            answer = self.store.answer(tool, key)
            if answer is None:
                answer = make()
                self.store.save_answer(tool, key, answer)
            return answer

    def call(self, tool: str, args: dict) -> dict:
        fn = {"describe": self.describe, "start_session": self.start_session, "deliver": self.deliver,
              "status": self.status, "stop": self.stop}.get(tool)
        if not fn:
            raise ValueError(f"unknown tool: {tool}")
        return fn(args or {})

    def describe(self, _args=None) -> dict:
        out = {"contract": "operator", "contract_version": "1", "name": "operator-agent", "version": VERSION}
        if os.environ.get("OPERATOR_REPO_URL"):
            out["repo_url"] = os.environ["OPERATOR_REPO_URL"]
        return out

    def start_session(self, a: dict) -> dict:
        run_id = a.get("run_id")
        if not run_id:
            return {"accepted": False, "message": "run_id is required"}

        def make():
            world = dict(a.get("world") or {})
            self.store.put("run", {"run_id": run_id, "world": world})
            self.store.put("stopped", False)
            self.store.put("stop_requested", False)
            public = {**a, "world": {k: v for k, v in world.items() if k != "operator_token"}}
            self._write_json("session.json", public)
            url = str(world.get("mcp_url", ""))
            if url.startswith("https://"):
                threading.Thread(target=self._learn_tools, args=(url, world.get("operator_token", "")),
                                 daemon=True).start()
            return {"accepted": True}
        return self._once("start_session", run_id, make)

    def _learn_tools(self, url: str, token: str) -> None:
        try:
            tools = self.list_world_tools(url, token)
            self._write_json("world_tools.json", tools)
            log.info("world tools: %s", ", ".join(t.get("name", "?") for t in tools))
        except Exception as e:                       # never log the token
            log.warning("could not list world tools: %s", type(e).__name__)

    def _write_json(self, name: str, value) -> None:
        (self.dir / name).write_text(json.dumps(value, indent=2, default=str))

    def deliver(self, a: dict) -> dict:
        eid = a.get("event_id")
        if not eid:
            raise ValueError("event_id is required")

        def make():
            self.store.run("INSERT OR IGNORE INTO events VALUES(?,?,?,?)",
                           (f"{self.gate.run_id()}:{eid}", a.get("kind"), a.get("virtual_now"), json.dumps(a.get("payload"))))
            if self.store.get("stop_requested"):
                return {"event_id": eid, "status": "ignored", "summary": "stopped by the owner"}
            if not self.handler:
                return {"event_id": eid, "status": "ignored", "summary": "recorded; no agents connected yet"}
            self._in_flight.add(eid)
            try:
                return {"event_id": eid, "status": "handled", "summary": str(self.handler(a, self))[:2000]}
            finally:
                self._in_flight.discard(eid)
        return self._once("deliver", eid, make)

    def status(self, _args=None) -> dict:
        busy = sorted(self._in_flight)
        state = "stopped" if self.store.get("stop_requested") else "working" if busy else "idle"
        return {"state": state, "in_flight": busy}

    def stop(self, a: dict) -> dict:
        sid = a.get("stop_id")
        if not sid:
            raise ValueError("stop_id is required")

        def make():
            self.gate.stop()
            return {"stopped": True, "open_actions": self.gate.open_actions()}
        return self._once("stop", sid, make)
