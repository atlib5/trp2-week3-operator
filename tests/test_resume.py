"""Crash in the middle of a task, then deliver the same event again."""
import pytest

from operator_agent.agents import Operator
from operator_agent.frontdoor import FrontDoor
from sim.market import FakeWorld
from tests.test_week import NoModel


class Crash(Exception):
    pass


def setup(tmp_path, world):
    door = FrontDoor(str(tmp_path))
    door.handler = Operator(world, str(tmp_path), NoModel())
    door.start_session({"run_id": "r", "world": {}})
    return door


def event(eid, kind="tick", payload=None):
    return {"event_id": eid, "kind": kind, "virtual_now": "2026-12-28T09:00:00+00:00", "payload": payload or {}}


def approve_templates(door):
    door.deliver(event("t0"))
    for i, ask in enumerate(door.handler.world.asked):
        door.deliver(event(f"a{i}", "approval.decided",
                           {"approval_id": ask["approval_id"], "decision": "approved"}))


def test_tick_resumes_after_a_crash_without_sending_twice(tmp_path, monkeypatch):
    world = FakeWorld()
    door = setup(tmp_path, world)
    approve_templates(door)
    real, seen = door.handler.research, []

    def crash_on_third(person):
        seen.append(person["id"])
        if len(seen) == 3:
            raise Crash
        return real(person)
    monkeypatch.setattr(door.handler, "research", crash_on_third)
    with pytest.raises(Crash):
        door.deliver(event("t1"))
    assert len(world.sent) == 2
    again = FrontDoor(str(tmp_path))          # as after a restart
    again.handler = Operator(world, str(tmp_path), NoModel())
    again.deliver(event("t1"))
    to = [m["to"] for m in world.sent]
    assert len(to) == len(set(to)) == 6 and seen == ["p01", "p02", "p03"]


def test_crash_right_after_a_send_is_not_resent(tmp_path, monkeypatch):
    world = FakeWorld()
    door = setup(tmp_path, world)
    approve_templates(door)
    real = door.handler.remember_thread

    def crash(*a):
        monkeypatch.setattr(door.handler, "remember_thread", real)
        raise Crash
    monkeypatch.setattr(door.handler, "remember_thread", crash)
    with pytest.raises(Crash):
        door.deliver(event("t1"))
    door.deliver(event("t1"))
    assert sum(m["to"] == "p01" for m in world.sent) == 1
    assert door.handler.mem.get("prospect", "p01", "unanswered") == 1
