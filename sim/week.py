"""uv run python -m sim.week   (four simulated weeks; uses the model in .env if set)"""
import json
import shutil
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv

from operator_agent.agents import Operator
from operator_agent.frontdoor import FrontDoor
from operator_agent.llm import Model
from sim.market import FakeWorld

START = datetime(2026, 12, 28, 9, tzinfo=timezone.utc)


def run(out: str = "data/sim", model: Model | None = None):
    shutil.rmtree(out, ignore_errors=True)
    world = FakeWorld()
    door = FrontDoor(out)
    door.handler = Operator(world, out, model)
    door.start_session({"run_id": "sim", "world": {}})
    for day in range(28):
        world.day = day
        events = [(k, p) for due, k, p in world.queue if due <= day]
        world.queue = [q for q in world.queue if q[0] > day]
        events.append(("tick", {}))
        for i, (kind, payload) in enumerate(events):
            now = (START + timedelta(days=day, minutes=i)).isoformat()
            door.deliver({"event_id": f"d{day}-{i}", "kind": kind, "virtual_now": now, "payload": payload})
        if day % 7 == 6:
            rows = door.store.run("SELECT scope,subject,field,value,source,at,replaced_by FROM memory")
            Path(out, f"memory-week-{day // 7 + 1}.json").write_text(json.dumps(rows, indent=1))
    return world, door


def summary(world, door) -> str:
    states = Counter(json.loads(v) for (v,) in door.store.run(
        "SELECT value FROM memory WHERE field='status' AND replaced_by IS NULL"))
    m = door.handler.model
    return "\n".join([f"prospects: {len(world.people)}", f"messages sent: {len(world.sent)}",
                      f"calls booked: {len(world.calls)}", f"pilots ordered: {len(world.orders)}",
                      f"end states: {dict(states)}", f"owner notices: {len(world.notes)}",
                      f"model calls: {m.calls}, failed: {m.failures}, tokens: {m.tokens}"])


if __name__ == "__main__":
    load_dotenv()
    print(summary(*run()))
