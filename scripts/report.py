"""uv run python -m scripts.report [folder]  -> counts and cost from the traces; also exports market/"""
import collections
import json
import sys
from pathlib import Path

from sim.market import LINES, prospects

ROOT = Path(__file__).resolve().parent.parent


def report(folder: str) -> str:
    rows = [json.loads(x) for x in Path(folder, "traces.jsonl").read_text().splitlines()]
    count = collections.Counter
    writes = count((r["agent"], r["tool"]) for r in rows if r["action"] == "write")
    tokens, chars, days = count(), count(), count()
    for r in rows:
        tokens[r["agent"]] += r.get("tokens", 0)
        days[r["at"][:10]] += r.get("tokens", 0)
        chars[r["agent"]] = max(chars[r["agent"]], r.get("context_chars", 0))
    out = ["| Agent | Writes | Tokens | Largest context (characters) |", "|---|---|---|---|"]
    for a in ("lead", "research", "outreach", "conversation", "delivery"):
        done = ", ".join(f"{t} {n}" for (who, t), n in sorted(writes.items()) if who == a) or "none"
        out.append(f"| {a} | {done} | {tokens[a]} | {chars[a]} |")
    used = [n for n in days.values() if n]
    out += ["", f"Model tokens: {sum(tokens.values())}; most in one simulated day: {max(used, default=0)}.",
            f"Sends by tier: {dict(count(r['tier'] for r in rows if r['action'] == 'send'))}"]
    out += [f"Forecast: {json.dumps({k: v for k, v in r.items() if k not in ('at', 'event_id', 'trigger', 'agent', 'action')})}"
            for r in rows if r["action"].startswith("forecast")]
    return "\n".join(out)


def export_market() -> None:
    people = [{**p, "replies": LINES[p["behaviour"]]} for p in prospects()]
    (ROOT / "market").mkdir(exist_ok=True)
    (ROOT / "market/prospects.json").write_text(json.dumps(people, indent=2) + "\n")
    (ROOT / "market/owner_script.md").write_text(
        "# Owner script\n\nImplemented in `sim/market.py`.\n\n- Approval requests are decided the next day.\n"
        "- A request that mentions a discount is rejected; all others are approved.\n"
        "- A pilot order reports `building` after 2 days and `live` after 5.\n")


if __name__ == "__main__":
    export_market()
    print(report(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "data/sim")))
