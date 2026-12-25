import json

from operator_agent.memory import Memory
from sim.week import run
from tests.test_week import NoModel, who


def test_forget_removes_what_was_said_and_nobody_writes_again(tmp_path):
    world, door = run(str(tmp_path), NoModel())
    pid = who(world, "forget")[0]
    mem = Memory(door.store, ns="sim")
    assert set(mem.about("prospect", pid)) <= {"opted_out", "status"}
    assert sum(m["to"] == pid for m in world.sent) == 1
    assert "delete our data" not in (tmp_path / "traces.jsonl").read_text()
    assert not any("delete our data" in (p or "") for (p,) in door.store.run("SELECT payload FROM events"))


def test_a_promised_call_is_remembered_and_repeated(tmp_path):
    world, door = run(str(tmp_path), NoModel())
    agent, pid = door.handler, world.calls[0]["with"]
    before = len(world.sent)
    door.deliver({"event_id": "later", "kind": "mail.received", "virtual_now": "2027-02-01T09:00:00+00:00",
                  "payload": {"message_id": "z", "from": pid, "text": "What evidence do you have?"}})
    assert world.calls[0]["slot"] in world.sent[before]["body"]
    assert world.calls[0]["slot"] in agent.last_context


def test_every_write_is_traced_and_the_forecast_is_scored(tmp_path):
    world, _ = run(str(tmp_path), NoModel())
    rows = [json.loads(x) for x in (tmp_path / "traces.jsonl").read_text().splitlines()]
    traced = [r["tool"] for r in rows if r["action"] == "write"]
    assert traced.count("send_mail") == len(world.sent) and traced.count("book_call") == len(world.calls)
    assert any(r["action"] == "forecast_scored" for r in rows)
