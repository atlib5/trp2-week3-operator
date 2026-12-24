"""Everything that must survive a restart, in one SQLite file."""
import json
import os
import sqlite3
import threading


class Store:
    def __init__(self, path: str):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        self._lock = threading.RLock()
        self.db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        os.chmod(path, 0o600)        # holds the world token
        self.db.executescript("""
          PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL;
          CREATE TABLE IF NOT EXISTS answers(tool TEXT, key TEXT, answer TEXT, PRIMARY KEY(tool,key));
          CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v TEXT);
          CREATE TABLE IF NOT EXISTS events(event_id TEXT PRIMARY KEY, kind TEXT, virtual_now TEXT, payload TEXT);
          CREATE TABLE IF NOT EXISTS actions(key TEXT PRIMARY KEY, tool TEXT, args TEXT, state TEXT, result TEXT);
        """)

    def run(self, sql: str, args: tuple = ()) -> list:
        with self._lock:
            return self.db.execute(sql, args).fetchall()

    def answer(self, tool: str, key: str):
        row = self.run("SELECT answer FROM answers WHERE tool=? AND key=?", (tool, key))
        return json.loads(row[0][0]) if row else None

    def save_answer(self, tool: str, key: str, answer: dict) -> None:
        self.run("INSERT OR IGNORE INTO answers VALUES(?,?,?)", (tool, key, json.dumps(answer)))

    def get(self, k: str, default=None):
        row = self.run("SELECT v FROM kv WHERE k=?", (k,))
        return json.loads(row[0][0]) if row else default

    def put(self, k: str, v) -> None:
        self.run("INSERT OR REPLACE INTO kv VALUES(?,?)", (k, json.dumps(v)))
