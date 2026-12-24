"""One OpenAI-compatible call. It returns None on any failure, so every caller needs a fallback."""
import json
import os
import re
import threading
import time

import httpx


class Model:
    def __init__(self, client: httpx.Client | None = None):
        self.base = os.environ.get("LLM_BASE_URL", "").rstrip("/")
        self.key = os.environ.get("LLM_API_KEY", "")
        self.name = os.environ.get("LLM_MODEL", "")
        self.c = client or httpx.Client(timeout=15)
        self.calls = self.failures = self.tokens = 0
        rpm = float(os.environ.get("LLM_RPM") or 8)      # free tiers refuse bursts
        self.gap, self._next, self._lock = 60 / rpm, 0.0, threading.Lock()

    def json(self, system: str, user: str) -> dict | None:
        if not (self.base and self.key and self.name):
            return None
        self.calls += 1
        with self._lock:
            time.sleep(max(0.0, self._next - time.monotonic()))
            self._next = time.monotonic() + self.gap
        try:
            r = self.c.post(f"{self.base}/chat/completions", headers={"Authorization": f"Bearer {self.key}"},
                            json={"model": self.name, "temperature": 0,
                                  "messages": [{"role": "system", "content": system},
                                               {"role": "user", "content": user}]})
            r.raise_for_status()
            body = r.json()
            self.tokens += (body.get("usage") or {}).get("total_tokens", 0)
            return json.loads(re.search(r"\{.*\}", body["choices"][0]["message"]["content"], re.S).group(0))
        except Exception as e:
            self.failures += 1
            code = getattr(getattr(e, "response", None), "status_code", "")
            print(f"model call failed: {type(e).__name__} {code}")      # never the key or the message
            return None
