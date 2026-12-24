"""Memory in three scopes. Every entry has a source and a time; a newer one replaces, never overwrites."""
import json

from .store import Store

SCOPES = ("prospect", "work", "business")


class Memory:
    def __init__(self, store: Store, ns: str = ""):
        self.store, self.ns = store, ns      # ns = run id: one market's memory never leaks into another
        store.run("""CREATE TABLE IF NOT EXISTS memory(id INTEGER PRIMARY KEY, scope TEXT, subject TEXT, field TEXT,
                     value TEXT, source TEXT, at TEXT, replaced_by INTEGER)""")

    def write(self, scope: str, subject: str, field: str, value, source: str, at: str) -> None:
        assert scope in SCOPES and source and at
        subject = f"{self.ns}/{subject}"
        with self.store._lock:
            self.store.run("INSERT INTO memory(scope,subject,field,value,source,at) VALUES(?,?,?,?,?,?)",
                           (scope, subject, field, json.dumps(value), source, at))
            new = self.store.run("SELECT last_insert_rowid()")[0][0]
            self.store.run("""UPDATE memory SET replaced_by=? WHERE scope=? AND subject=? AND field=?
                              AND replaced_by IS NULL AND id<>?""", (new, scope, subject, field, new))

    def get(self, scope: str, subject: str, field: str, default=None):
        subject = f"{self.ns}/{subject}"
        row = self.store.run("""SELECT value FROM memory WHERE scope=? AND subject=? AND field=?
                                AND replaced_by IS NULL""", (scope, subject, field))
        return json.loads(row[0][0]) if row else default

    def about(self, scope: str, subject: str) -> dict:
        subject = f"{self.ns}/{subject}"
        rows = self.store.run("""SELECT field,value,source,at FROM memory WHERE scope=? AND subject=?
                                 AND replaced_by IS NULL ORDER BY id""", (scope, subject))
        return {f: {"value": json.loads(v), "source": s, "at": a} for f, v, s, a in rows}

    def forget(self, person: str, at: str) -> None:
        opted_out = self.get("prospect", person, "opted_out")
        self.store.run("DELETE FROM memory WHERE scope='prospect' AND subject=?", (f"{self.ns}/{person}",))
        if opted_out:
            self.write("prospect", person, "opted_out", True, "forget request", at)
