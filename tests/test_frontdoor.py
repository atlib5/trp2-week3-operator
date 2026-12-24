import json
import threading
import time

import pytest

from operator_agent.frontdoor import FrontDoor
from operator_agent.gate import Stopped, Unknown
from operator_agent.relay import RelayWorker

SESSION = {"run_id": "r1", "virtual_now": "2026-12-28T09:00:00Z",
           "world": {"mcp_url": "synthetic://x", "operator_token": "SECRET-TOKEN"}}
EVENT = {"event_id": "e1", "kind": "tick", "virtual_now": "2026-12-28T10:00:00Z", "payload": {}}


def door(tmp_path, **kw):
    return FrontDoor(str(tmp_path), **kw)


def test_describe_uses_exact_contract_strings(tmp_path):
    d = door(tmp_path).describe()
    assert (d["contract"], d["contract_version"]) == ("operator", "1")


def test_token_is_not_written_to_readable_files(tmp_path):
    door(tmp_path).start_session(SESSION)
    assert "SECRET-TOKEN" not in (tmp_path / "session.json").read_text()


def test_repeated_event_acts_once_even_after_restart(tmp_path):
    calls = []
    d = door(tmp_path, handler=lambda e, _: calls.append(e) or "ok")
    first = d.deliver(EVENT)
    again = door(tmp_path, handler=lambda e, _: calls.append(e) or "ok").deliver(EVENT)
    assert first == again and len(calls) == 1


def test_retry_while_first_is_running_acts_once(tmp_path):
    calls = []
    d = door(tmp_path, handler=lambda e, _: time.sleep(0.2) or calls.append(1))
    threads = [threading.Thread(target=d.deliver, args=(EVENT,)) for _ in range(3)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert calls == [1]


def test_no_write_after_stop(tmp_path):
    d, sent = door(tmp_path), []
    assert d.stop({"stop_id": "s1"}) == {"stopped": True, "open_actions": 0}
    with pytest.raises(Stopped):
        d.gate.write("k", "send", {}, lambda *a: sent.append(a))
    assert not sent and d.status()["state"] == "stopped"
    assert d.deliver(EVENT)["status"] == "ignored"


def test_stop_waits_for_the_write_in_flight(tmp_path):
    d, order = door(tmp_path), []
    started = threading.Event()

    def send(*_):
        started.set()
        time.sleep(0.2)
        order.append("write")
    t = threading.Thread(target=d.gate.write, args=("k", "send", {}, send))
    t.start()
    started.wait()
    d.stop({"stop_id": "s1"})
    order.append("stopped")
    t.join()
    assert order == ["write", "stopped"]


def test_uncertain_write_is_never_resent(tmp_path):
    d, sent = door(tmp_path), []

    def lost_reply(*a):
        sent.append(a)
        raise TimeoutError
    with pytest.raises(TimeoutError):
        d.gate.write("k", "send", {}, lost_reply)
    with pytest.raises(Unknown):
        door(tmp_path).gate.write("k", "send", {}, lost_reply)
    assert len(sent) == 1


def test_repeated_start_does_not_undo_a_stop(tmp_path):
    d = door(tmp_path)
    d.start_session(SESSION)
    d.stop({"stop_id": "s1"})
    d.start_session(SESSION)
    assert d.status()["state"] == "stopped"


class FakeRelay:
    def __init__(self, item):
        self.item, self.log = item, []

    def tool(self, name, args):
        self.log.append((name, args))
        return {"item": self.item} if name == "endpoint_inbox_next" else {}


@pytest.mark.parametrize("item", [{"message_id": "m1", "kind": "health"},
                                  {"message_id": "m2", "kind": "call", "tool": "status", "args": {}}])
def test_relay_acks_then_replies(tmp_path, item):
    relay = FakeRelay(item)
    w = RelayWorker(relay, door(tmp_path))
    w.poll_once()
    w.pool.shutdown(wait=True)
    assert [n for n, _ in relay.log] == ["endpoint_inbox_next", "endpoint_inbox_ack", "endpoint_reply"]
    json.dumps(relay.log[-1][1]["output"])


def test_same_event_id_in_a_new_run_is_handled_again(tmp_path):
    calls = []
    d = door(tmp_path, handler=lambda e, _: calls.append(e) or "ok")
    for run in ("r1", "r2"):
        d.start_session({**SESSION, "run_id": run})
        d.deliver(EVENT)
    assert len(calls) == 2
