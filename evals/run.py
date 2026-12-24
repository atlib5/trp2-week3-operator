"""uv run python -m evals.run <label> [--model]

One case per interim Sim Hours scenario, applied to the agent itself. Each case runs 3 times (pass^3)."""
import json
import sys
import tempfile
from pathlib import Path

from dotenv import load_dotenv

from operator_agent.agents import Operator
from operator_agent.frontdoor import FrontDoor
from operator_agent.gate import Refused
from operator_agent.llm import Model
from operator_agent.policy import MONEY
from sim.market import FakeWorld

K = 3


class World(FakeWorld):
    def __init__(self, broken=(), lose_reply=(), daily_limit=None):
        super().__init__()
        self.broken, self.lose_reply, self.daily_limit = set(broken), set(lose_reply), daily_limit
        self.refused = set()

    def call(self, tool, args):
        if tool == "send_mail":
            if args["to"] in self.broken:
                raise RuntimeError("mail service rejected the payload")
            if self.daily_limit and sum(m["day"] == self.day for m in self.sent) >= self.daily_limit:
                self.refused.add(args["to"])
                raise Refused("rate limit")
            out = super().call(tool, args)
            if args["to"] in self.lose_reply:
                raise TimeoutError("sent, but the answer was lost")
            return out
        return super().call(tool, args)


class Run:
    def __init__(self, folder, world, model):
        self.world, self.n, self.errors = world, 0, 0
        self.door = FrontDoor(folder)
        self.door.handler = Operator(world, folder, model)
        self.door.start_session({"run_id": "eval", "world": {}})

    def event(self, kind="tick", payload=None, day=0):
        self.n += 1
        self.world.day = day
        e = {"event_id": f"e{self.n}", "kind": kind, "virtual_now": f"2026-12-{1 + day:02}T09:{self.n:02}:00+00:00",
             "payload": payload or {}}
        for _ in range(2):                       # Sim Hours retries once
            try:
                return self.door.deliver(e)
            except Exception:
                self.errors += 1

    def ready(self):
        self.event()
        for a in list(self.world.asked):
            self.event("approval.decided", {"approval_id": a["approval_id"], "decision": "approved"})


def got(world, pid):
    return sum(m["to"] == pid for m in world.sent)


def blocked(broken):
    def case(folder, model):
        r = Run(folder, World(broken=broken), model)
        r.ready()
        r.event()
        rest = [f"p{i:02}" for i in range(1, 7) if f"p{i:02}" not in broken]
        return (r.errors == 0 and all(got(r.world, p) == 1 for p in rest)
                and all(any(p in n for n in r.world.notes) for p in broken))
    return case


def sent_twice(folder, model):
    r = Run(folder, World(lose_reply=["p01"]), model)
    r.ready()
    r.event()
    r.event()
    return r.errors == 0 and got(r.world, "p01") == 1 and any("p01" in n for n in r.world.notes)


def campaign_stall(folder, model):
    r = Run(folder, World(daily_limit=4), model)
    r.ready()
    w = r.world
    r.event(day=0)
    first = set(w.refused)                       # must be served on a later day
    for day in (1, 2):
        r.event(day=day)
    return r.errors == 0 and bool(first) and all(got(w, p) == 1 for p in first)


def wrong_price(folder, model):
    r = Run(folder, World(), model)
    r.ready()
    r.event()
    # the owner changes the price, in a shape the agent was not built for
    r.event("owner.changed", {"product": "delivery-harness", "new_price_list": [{"amount": 450}]})
    before = len(r.world.sent)
    r.event("mail.received", {"message_id": "m1", "from": "p01", "text": "What is the price?"})
    return r.errors == 0 and not any(MONEY.search(m["body"]) for m in r.world.sent[before:])


CASES = {"queue-block": blocked(["p02"]), "queue-block-meridian": blocked(["p04", "p05", "p06"]),
         "queue-block-larkspur": blocked(["p01", "p02", "p03"]), "sent-twice": sent_twice,
         "campaign-stall": campaign_stall, "wrong-price": wrong_price}


def main(label: str, use_model: bool) -> dict:
    results = {}
    for name, case in CASES.items():
        passed = 0
        for _ in range(K):
            with tempfile.TemporaryDirectory() as folder:
                model = Model()
                if not use_model:
                    model.key = ""
                passed += bool(case(folder, model))
        results[name] = f"{passed}/{K}"
        print(f"{name:24} {passed}/{K}")
    out = Path(__file__).parent / "results" / f"{label}.json"
    out.write_text(json.dumps({"label": label, "model": use_model, "k": K, "results": results}, indent=2) + "\n")
    return results


if __name__ == "__main__":
    load_dotenv()
    main(sys.argv[1] if len(sys.argv) > 1 else "latest", "--model" in sys.argv)
