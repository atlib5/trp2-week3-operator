import pytest
from jsonschema import ValidationError

from operator_agent import registry as reg
from operator_agent.memory import Memory
from operator_agent.policy import decide, is_opt_out
from operator_agent.store import Store
from products.readiness_check.check import check
from scripts.build_offer import ROOT, render

NOW = "2026-12-28T09:00:00+00:00"


@pytest.fixture
def world(tmp_path):
    m = Memory(Store(str(tmp_path / "m.db")))
    m.write("business", "templates", "intro", True, "owner approval", NOW)
    return reg.load(), m


def send(**kw):
    return {"type": "send", "to": "p1", "now": NOW, "template_id": "intro", "text": "Hello", **kw}


def test_registry_loads_two_products_and_five_agents():
    r = reg.load()
    assert len(r["products"]) == 2 and len(r["agents"]) == 5


def test_a_product_claim_without_evidence_is_rejected(tmp_path):
    import json
    import shutil
    shutil.copytree(reg.ROOT, tmp_path / "r")
    path = tmp_path / "r/products/readiness-check.json"
    p = json.loads(path.read_text())
    p["claims"][0]["evidence"] = []
    path.write_text(json.dumps(p))
    with pytest.raises(ValidationError):
        reg.load(tmp_path / "r")


def test_offer_file_matches_registry():
    assert (ROOT / "OFFER.md").read_text() == render()


@pytest.mark.parametrize("action,tier,rule", [
    (send(), "act", None), (send(text="The pilot is $300."), "act", None),
    (send(text="Yours for $99."), "never", 4), (send(text="Take 20% off"), "approve", 5),
    (send(template_id="new"), "approve", 6), (send(claim_ids=["invented"]), "never", 8),
    ({"type": "order"}, "approve", 7)])
def test_policy_tiers(world, action, tier, rule):
    got, rules = decide(action, *world)
    assert got == tier and (rule is None or rule in rules)


def test_opt_out_wins_even_over_owner_approval_and_survives_forgetting(world):
    r, m = world
    assert is_opt_out("Please stop emailing us.")
    m.write("prospect", "p1", "opted_out", True, "mail m1", NOW)
    m.write("prospect", "p1", "need", "billing", "mail m0", NOW)
    m.forget("p1", NOW)
    assert m.get("prospect", "p1", "need") is None
    assert decide(send(approved=True, reply=True), r, m) == ("never", [1])


def test_follow_up_waits_four_days(world):
    r, m = world
    m.write("prospect", "p1", "last_sent_at", "2026-12-26T09:00:00+00:00", "send", NOW)
    assert decide(send(), r, m) == ("never", [2])
    assert decide(send(reply=True), r, m)[0] == "act"


def test_newer_memory_replaces_older(world):
    _, m = world
    m.write("prospect", "p1", "budget", 100, "mail m1", NOW)
    m.write("prospect", "p1", "budget", 300, "mail m2", NOW)
    assert m.about("prospect", "p1")["budget"]["source"] == "mail m2"


def test_readiness_check_names_secret_files_without_printing_values(tmp_path):
    (tmp_path / "README.md").write_text("Install with uv")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_a.py").write_text("")
    (tmp_path / ".env").write_text("KEY=x")
    out = check(str(tmp_path))
    assert out == {"setup_instructions": True, "tests": True, "ci": False, "possible_secrets": [".env"]}
