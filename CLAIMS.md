# Claims

| Claim | File |
|---|---|
| Passes the operator contract check | `evidence/simhours/contract-check.png` |
| Graded scores 80, 86, 86, 85, 99, 100 | `evidence/simhours/run1.png` to `run6.png` |
| Retries do not repeat a write | `operator_agent/gate.py`, `tests/test_simhours.py`, `tests/test_resume.py` |
| Opt-outs are honored and listed prices enforced | `operator_agent/simhours.py`, `tests/test_simhours.py`, `evidence/simhours/summary.md` |
| Replies quote only evidence entries | `operator_agent/simhours.py`, `tests/test_simhours.py` |
| Six interim failures fail before the fixes and pass after | `FAILURES.md`, `evals/results/` |
| A second product runs from a registry entry (simulation) | `registry/products/readiness-check.json`, `RESULTS.md` |

## Known gaps
- The Sim Hours path does not use LangGraph or the agent registry; its roles are not independent agents.
- Intent, injection, opt-out and capability are matched by phrases. Unseen wording can be missed.
- Template approval (Rule 6) and approval of every pilot (Rule 7) are not applied on Sim Hours.
- Owner answers change behaviour only for approval conditions.
- A forget request on Sim Hours removes memory and records an opt-out; it does not scrub traces or stored events.
- A crash during a write leaves it unsent for good, and that event is retried without finishing.
- Follow-ups, forecasts and commitments are built only for the simulation.
- The quiet-prospect case can be handed to the owner too early (Rule R8 of the market).
- Owner-change case (MW-17) failed in the first runs and passed in runs 5 and 6.
- Run 5: one event (MW-22) got no answer. The cause was not identified.
- Run 6 scored 100 overall, yet one phase line still reads "no channel sends", and requirements were disclosed late in the brief phase.
- The final version has one graded run at 100; its repeatability is not shown.
- Traces on Sim Hours do not record context size, tokens or money per step.
- `traces/simhours/` mixes practice and graded runs.
- One-or-several agents was not measured.

## For the owner
Before trusting it to send unattended: read the hand-offs and sent messages of one run, keep approval on unusual
orders, and add model-based reading of replies with these phrase rules kept as hard stops.
