"""The only way to write to the world: kill switch first, then exactly-once record.

stop() takes the same lock as write(), so once stop returns no write is running
and none can start."""
import json
import threading

from .store import Store


class Stopped(Exception):
    pass


class Unknown(Exception):
    """An earlier attempt may or may not have happened: check the world, do not resend."""


class Gate:
    def __init__(self, store: Store):
        self.store = store
        self.lock = threading.Lock()

    def run_id(self) -> str:
        return (self.store.get("run") or {}).get("run_id", "")

    def write(self, key: str, tool: str, args: dict, send):
        """send(tool, args) must time out in under 10 s so that stop answers within 15 s."""
        with self.lock:
            key = f"{self.run_id()}:{key}"
            if self.store.get("stopped"):
                raise Stopped(key)
            row = self.store.run("SELECT state,result FROM actions WHERE key=?", (key,))
            if row:
                if row[0][0] == "done":
                    return json.loads(row[0][1])
                raise Unknown(key)
            self.store.run("INSERT INTO actions VALUES(?,?,?,'pending',NULL)", (key, tool, json.dumps(args)))
            try:
                result = send(tool, args)      # any other failure leaves 'pending' on purpose
            except Refused:                    # it definitely did not happen, so it may be tried later
                self.store.run("DELETE FROM actions WHERE key=?", (key,))
                raise
            self.store.run("UPDATE actions SET state='done',result=? WHERE key=?", (json.dumps(result), key))
            return result

    def stop(self) -> None:
        self.store.put("stop_requested", True)
        with self.lock:
            self.store.put("stopped", True)

    def open_actions(self) -> int:
        mine = f"{self.run_id()}:"
        return self.store.run("SELECT COUNT(*) FROM actions WHERE state='pending' AND substr(key,1,?)=?",
                              (len(mine), mine))[0][0]


class Refused(Exception):
    """The world answered that the action did not happen (for example, a rate limit)."""
