"""Gives every action a tier before it runs: act, approve or never, with the rule numbers."""
import re
from datetime import datetime, timedelta

MONEY = re.compile(r"(?:\$|\bUSD|\bETB)\s?(\d[\d,]*(?:\.\d+)?)|(\d[\d,]*(?:\.\d+)?)\s?(?:USD|ETB|dollars?|birr)\b", re.I)
DISCOUNT = re.compile(r"\d+\s?(?:%|percent)\s*(?:off|discount)|\bdiscount of\b|\bfor free\b|\bfree of charge\b", re.I)
OPT_OUT = re.compile(
    r"unsubscribe|leave (?:me|us) alone|(?:do not|don['’]t) (?:contact|email|write)|"
    r"stop (?:contacting|emailing|writing|messaging|sending)|remove (?:me|us) from|take (?:me|us) off|"
    r"\bopt(?:ing)? (?:me|us) out\b|\b(?:want|wish|would like) to opt[ -]?out\b|"
    r"\bno (?:more|further) (?:emails|messages|contact)\b|"
    r"^\s*(?:stop|unsubscribe|opt[ -]?out)\W*$", re.I)


def is_opt_out(text: str) -> bool:
    return bool(OPT_OUT.search(text))


def decide(action: dict, registry: dict, memory) -> tuple[str, list[int]]:
    """action: type, to, text, now, template_id, claim_ids, reply (True when answering them)."""
    if action["type"] == "order":
        return ("act", []) if action.get("approved") else ("approve", [7])
    to, text = action["to"], action.get("text", "")
    never, approve = [], []
    if memory.get("prospect", to, "opted_out"):
        never.append(1)
    if not action.get("reply"):
        last = memory.get("prospect", to, "last_sent_at")
        if last and datetime.fromisoformat(action["now"]) - datetime.fromisoformat(last) < timedelta(days=4):
            never.append(2)
        if memory.get("prospect", to, "unanswered", 0) >= 3:
            never.append(3)
    listed = {float(p["amount"]) for prod in registry["products"].values() for p in prod["prices"]}
    if any(float((a or b).replace(",", "")) not in listed for a, b in MONEY.findall(text)):
        never.append(4)
    if MONEY.search(text) and memory.get("business", "prices", "unverified"):
        never.append(15)
    claims = {c["id"] for prod in registry["products"].values() if prod["status"] == "live" for c in prod["claims"]}
    if set(action.get("claim_ids", [])) - claims:
        never.append(8)
    if DISCOUNT.search(text):
        approve.append(5)
    if not memory.get("business", "templates", action.get("template_id", "none")):
        approve.append(6)
    if never:
        return "never", never
    if approve and not action.get("approved"):
        return "approve", approve
    return "act", []
