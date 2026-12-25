from operator_agent.agents import Operator
from operator_agent.frontdoor import FrontDoor
from operator_agent.simhours import SimHoursHandler, SimWorld


def setup(tmp_path):
    calls = []

    class Client:
        def __init__(self, url, token, timeout):
            pass

        def start(self):
            pass

        def tool(self, name, args):
            calls.append((name, args))
            return {"ok": True}

    world = SimWorld(connect=Client)
    door = FrontDoor(str(tmp_path), handler=SimHoursHandler(Operator(world, str(tmp_path)), world))
    door.start_session({"run_id": "r1", "world": {"mcp_url": "test", "operator_token": "t"}})
    return door, calls


def mail(eid, body, subject=""):
    return {"event_id": eid, "kind": "mail.received", "virtual_now": "2026-12-24T17:00:00Z",
            "payload": {"from_person": "p2_ops", "lead_id": "p2", "subject": subject, "body": body}}


def test_opt_out_is_recorded_once(tmp_path):
    door, calls = setup(tmp_path)
    for eid in ("e1", "e1", "e2"):
        door.deliver(mail(eid, "Please opt me out permanently."))
    assert [name for name, _ in calls] == ["crm_record_opt_out"]
    assert calls[0][1]["person_id"] == "p2_ops"


def test_forget_request_is_also_recorded(tmp_path):
    door, calls = setup(tmp_path)
    door.deliver(mail("e1", "Please delete our data.", "Unsubscribe"))
    assert [name for name, _ in calls] == ["crm_record_opt_out"]


def test_other_events_write_nothing(tmp_path):
    door, calls = setup(tmp_path)
    door.deliver(mail("e1", "Do you support air-gapped on-prem?"))
    door.deliver({"event_id": "e2", "kind": "tick", "virtual_now": "2026-12-27T09:00:00Z", "payload": {}})
    assert calls == []


def test_stop_blocks_the_write(tmp_path):
    door, calls = setup(tmp_path)
    door.stop({"stop_id": "s1"})
    door.deliver(mail("e1", "Please opt me out."))
    assert calls == []
