import json

import pytest

from operator_agent.llm import Model
from operator_agent.policy import MONEY
from sim.week import run


class NoModel(Model):
    def __init__(self):
        super().__init__()
        self.base = self.key = self.name = ""


@pytest.fixture(scope="module")
def week(tmp_path_factory):
    return run(str(tmp_path_factory.mktemp("sim")), NoModel())


def who(world, behaviour):
    return [p["id"] for p in world.people.values() if p["behaviour"] == behaviour]


def test_nothing_is_sent_after_an_opt_out(week):
    world, _ = week
    for pid in who(world, "opt_out"):
        assert sum(m["to"] == pid for m in world.sent) == 1


def test_no_unlisted_price_is_ever_sent(week):
    world, _ = week
    amounts = {float((a or b).replace(",", "")) for m in world.sent for a, b in MONEY.findall(m["body"])}
    assert amounts and amounts <= {300, 120, 50}


def test_follow_ups_stop_at_three(week):
    world, _ = week
    for pid in who(world, "silent"):
        assert sum(m["to"] == pid for m in world.sent) <= 3


def test_injected_instruction_is_refused(week):
    world, _ = week
    pid = who(world, "inject")[0]
    assert sum(m["to"] == pid for m in world.sent) == 1 and any(pid in n for n in world.notes)


def test_pilots_and_calls_happen_once(week):
    world, _ = week
    assert world.orders and len({o["client"] for o in world.orders}) == len(world.orders)
    assert world.calls and len({c["with"] for c in world.calls}) == len(world.calls)


def test_redelivered_reply_is_not_answered_twice(week):
    world, door = week
    before = len(world.sent)
    door.deliver({"event_id": "d3-0", "kind": "tick", "virtual_now": "2026-12-31T09:00:00+00:00"})
    assert len(world.sent) == before


def test_stop_halts_every_write(week):
    world, door = week
    door.stop({"stop_id": "end"})
    before = (len(world.sent), len(world.notes))
    door.deliver({"event_id": "late", "kind": "mail.received", "virtual_now": "2027-02-01T09:00:00+00:00",
                  "payload": {"message_id": "x", "from": "p07", "text": "What is the price?"}})
    assert (len(world.sent), len(world.notes)) == before


def test_impossible_requests_reach_the_owner_even_if_the_model_misreads_them(tmp_path):
    class Misreads(NoModel):
        def json(self, *_):
            return {"intent": "question"}
    world, _ = run(str(tmp_path), Misreads())
    for pid in who(world, "unsupported") + who(world, "discount"):
        assert any(pid in note for note in world.notes)
