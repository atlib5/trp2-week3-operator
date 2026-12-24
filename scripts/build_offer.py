"""Writes OFFER.md from the product entries, so the two never disagree."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from operator_agent.registry import load


def render() -> str:
    out = ["# Offer", "", "Generated from `registry/products/` by `scripts/build_offer.py`. Do not edit by hand."]
    for p in load()["products"].values():
        if p["status"] != "live":
            continue
        out += ["", f"## {p['name']}", "", f"**Delivers:** {p['delivers']}.", f"**For:** {p['for_whom']}.", "", "**Price**", ""]
        out += [f"- ${x['amount']} {x['currency']}: {x['unit']}" for x in p["prices"]]
        out += ["", "**What it can show**", ""]
        out += [f"- {c['text']} Evidence: {', '.join(f'`{e}`' for e in c['evidence'])}" for c in p["claims"]]
        out += ["", "**What it does not do**", ""] + [f"- {x}." for x in p["limits"]]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    (ROOT / "OFFER.md").write_text(render())
