"""Copies Sim Hours run records into the repository. Stops if a secret would be copied."""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data, out, ev = ROOT / "data", ROOT / "traces/simhours", ROOT / "evidence/simhours"
out.mkdir(parents=True, exist_ok=True)
ev.mkdir(parents=True, exist_ok=True)
db = sqlite3.connect(f"file:{data}/operator.db?mode=ro", uri=True)

secrets = []
env = ROOT / ".env"
if env.exists():
    secrets += [x.split("=", 1)[1].strip().strip("'\"") for x in env.read_text().splitlines()
                if "=" in x and ("KEY" in x.split("=")[0] or "SECRET" in x.split("=")[0])]
for (v,) in db.execute("select v from kv where k='run'"):
    secrets.append((json.loads(v).get("world") or {}).get("operator_token", ""))

for name in ("traces.jsonl", "answers.jsonl", "policy_pages.json"):
    if (data / name).exists():
        text = (data / name).read_text()
        if any(len(s) > 8 and s in text for s in secrets):
            raise SystemExit(f"{name} contains a secret; nothing more copied")
        (out / name).write_text(text)

runs = {}
for key, state, args, result in db.execute("select key,state,args,result from actions order by rowid"):
    runs.setdefault(key.split(":")[0], []).append((key, state, str(args), str(result)))
graded = [r.split(":")[0] for (r,) in db.execute("select event_id from events where event_id like '%:MW-%' order by rowid")]

lines = ["# Sim Hours graded runs, counted from the run records", "",
         "| Run id | Messages sent | Opt-outs | Sent after that person's opt-out | Orders accepted | Approvals asked |",
         "|---|---|---|---|---|---|"]
for run in dict.fromkeys(graded):
    sent = opted = after = orders = asked = 0
    out_people = []
    for key, state, args, result in runs.get(run, []):
        a = json.loads(args) if args.startswith("{") else {}
        if "person_id" in a and ":optout:" in key:
            out_people.append(a["person_id"])
            opted += 1
        if str(a.get("channel_id", "")).endswith("_email") and '"sent"' in result:
            sent += 1
            after += any(a["channel_id"] == f"{p}_email" for p in out_people)
        orders += ":order:" in key and '"accepted"' in result
        asked += ":approval:" in key and "approval_id" in result
    lines.append(f"| {run[:13]} | {sent} | {opted} | {after} | {orders} | {asked} |")
(ev / "summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
