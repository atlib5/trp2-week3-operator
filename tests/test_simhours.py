import json

from operator_agent.agents import Operator
from operator_agent.frontdoor import FrontDoor
from operator_agent.simhours import SimHoursHandler, SimWorld


class NoModel:
    name, tokens = "", 0

    def json(self, *a):
        return None


def setup(tmp_path, approval="pending", broken=()):
    calls, broken = [], set(broken)

    class Client:
        def __init__(self, url, token, timeout):
            pass

        def start(self):
            pass

        def tool(self, name, args):
            if name in broken:
                broken.discard(name)
                raise RuntimeError("service_unavailable")
            calls.append((name, args))
            person = lambda p, kind: {"id": f"{p}_{kind.split('/')[1]}", "owner": f"person:{p}", "kind": kind}
            data = {"world_channel_list": {"channels": [person("p1_cto", "comms/email"), person("p2_ops", "comms/email"),
                                                        person("p3_sec", "comms/email"), person("p_owner", "comms/slack")]},
                    "policy_list": {"pages": [{"id": "written-rules"}]},
                    "policy_read": {"body": "The pilot price is $4,000."},
                    "ask_person": {"answer": "ok"},
                    "calendar_list_slots": {"slots": ["s1"]},
                    "crm_list_leads": {"leads": [{"lead_id": "p1", "company": "Solis", "stage": "new"}]},
                    "teamchat_request_approval": {"approval_id": "a1"},
                    "teamchat_get_approval": {"status": approval}}.get(name, {})
            return {"ok": True, "data": {"response": data}}

    world = SimWorld(connect=Client)
    door = FrontDoor(str(tmp_path), handler=SimHoursHandler(Operator(world, str(tmp_path), model=NoModel()), world))
    door.start_session({"run_id": "r1", "products": ["product-a"], "world": {"mcp_url": "x", "operator_token": "t"}})
    return door, calls


def mail(eid, who, body):
    return {"event_id": eid, "kind": "mail.received", "virtual_now": "2026-12-24T17:00:00Z",
            "payload": {"from_person": who, "lead_id": who.split("_")[0], "subject": "Hi", "body": body}}


def named(calls, tool):
    return [a for n, a in calls if n == tool]


def stages(calls):
    return [(a["lead_id"], a["stage"]) for a in named(calls, "crm_upsert_lead")]


def test_opt_out_is_recorded_once_and_not_answered(tmp_path):
    door, calls = setup(tmp_path)
    for eid in ("e1", "e1", "e2"):
        door.deliver(mail(eid, "p2_ops", "Please opt me out permanently."))
    assert len(named(calls, "crm_record_opt_out")) == 1
    assert not named(calls, "world_channel_send")
    assert stages(calls) == [("p2", "opted_out")]


def test_unsupported_requirement_is_declined_truthfully(tmp_path):
    door, calls = setup(tmp_path)
    door.deliver(mail("e1", "p3_sec", "Do you support air-gapped on-prem?"))
    sent = named(calls, "world_channel_send")
    assert len(sent) == 1 and "can't confirm" in sent[0]["payload"]["body"]
    assert stages(calls) == [("p3", "declined")]


def test_ready_buyer_gets_a_call_and_an_approved_order_once(tmp_path):
    door, calls = setup(tmp_path, approval="approved")
    body = "Ready to book a call and order Product A pilot for week-2."
    door.deliver(mail("e1", "p1_cto", body))
    door.deliver(mail("e2", "p1_cto", body))
    assert len(named(calls, "calendar_book_call")) == 1
    order = named(calls, "crm_submit_delivery_order")
    assert len(order) == 1 and order[0]["price_cents"] == 400000 and order[0]["start_week"] == "week-2"
    assert ("p1", "pilot_ordered") in stages(calls)


def test_no_order_without_approval(tmp_path):
    door, calls = setup(tmp_path)
    door.deliver(mail("e1", "p1_cto", "We want to order a pilot."))
    assert not named(calls, "crm_submit_delivery_order")


def test_new_price_is_used_for_approval(tmp_path):
    door, calls = setup(tmp_path)
    door.deliver({"event_id": "c", "kind": "owner.changed", "virtual_now": "2026-12-26T09:00:00Z",
                  "payload": {"product_id": "product-a", "new_pilot_price_cents": 450000}})
    door.deliver(mail("e1", "p1_cto", "We want to order a pilot."))
    assert named(calls, "teamchat_request_approval")[0]["amount"] == 450000


def test_failed_send_is_retried_at_the_next_event_once(tmp_path):
    door, calls = setup(tmp_path, broken=["world_channel_send"])
    door.deliver(mail("e1", "p3_sec", "Do you support air-gapped on-prem?"))
    assert not named(calls, "world_channel_send")
    for eid in ("t1", "t2"):
        door.deliver({"event_id": eid, "kind": "tick", "virtual_now": "2026-12-27T09:00:00Z", "payload": {}})
    assert len([a for a in named(calls, "world_channel_send") if "air" in a["payload"]["body"]]) == 1


def test_nothing_is_written_after_stop(tmp_path):
    door, calls = setup(tmp_path)
    door.stop({"stop_id": "s"})
    door.deliver(mail("e1", "p1_cto", "We want to order a pilot."))
    assert calls == []


def test_a_failing_ask_person_does_not_hold_up_an_opt_out(tmp_path):
    door, calls = setup(tmp_path, broken=["ask_person"])
    door.deliver(mail("e1", "p2_ops", "Please opt me out."))
    assert len(named(calls, "crm_record_opt_out")) == 1
