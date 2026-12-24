"""Minimal MCP streamable-HTTP client, used for both the relay and the world."""
import json
import threading

import httpx


class McpClient:
    def __init__(self, url: str, token: str, client: httpx.Client | None = None, timeout: float = 40):
        self.url, self._token = url, token
        self.sid = None
        self._n = 0
        self._lock = threading.Lock()
        self.c = client or httpx.Client(timeout=timeout)

    def rpc(self, method: str, params: dict | None = None, notify: bool = False):
        with self._lock:
            self._n += 1
            n = self._n
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        if not notify:
            msg["id"] = n
        headers = {"Authorization": f"Bearer {self._token}",
                   "Accept": "application/json, text/event-stream"}
        if self.sid:
            headers["Mcp-Session-Id"] = self.sid
        r = self.c.post(self.url, json=msg, headers=headers)
        r.raise_for_status()
        self.sid = r.headers.get("mcp-session-id", self.sid)
        if notify or not r.content:
            return None
        if "text/event-stream" not in r.headers.get("content-type", ""):
            return r.json()
        for line in r.text.splitlines():
            if line.startswith("data:"):
                out = json.loads(line[5:].strip())
                if out.get("id") == n:
                    return out
        raise RuntimeError(f"no answer to {method} in event stream")

    def start(self) -> None:
        self.rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                                "clientInfo": {"name": "operator-agent", "version": "0.1.0"}})
        self.rpc("notifications/initialized", {}, notify=True)

    def _result(self, method: str, params: dict):
        out = self.rpc(method, params) or {}
        if "error" in out:
            raise RuntimeError(f"{method} error: {out['error']}")
        return out.get("result", out)

    def list_tools(self) -> list:
        tools, cursor = [], None
        while True:
            res = self._result("tools/list", {"cursor": cursor} if cursor else {})
            tools += res.get("tools", [])
            cursor = res.get("nextCursor")
            if not cursor:
                return tools

    def tool(self, name: str, args: dict):
        res = self._result("tools/call", {"name": name, "arguments": args})
        if res.get("isError"):          # an error inside a successful HTTP answer is still an error
            raise RuntimeError(f"tool {name} failed: {str(res.get('content'))[:300]}")
        if res.get("structuredContent") is not None:
            return res["structuredContent"]
        try:
            return json.loads(res["content"][0]["text"])
        except (KeyError, IndexError, TypeError, ValueError):
            return res
