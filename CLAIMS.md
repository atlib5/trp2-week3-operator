# Claims

| Claim | File |
|---|---|
| Passes the operator@1.0.0 contract check | screenshot to attach |
| No message is repeated after a crash, in the simulation | `tests/test_resume.py`, `operator_agent/gate.py` |
| Opt-outs, follow-up limits and listed prices are enforced in code | `operator_agent/policy.py`, `tests/test_core.py`, `tests/test_week.py` |
| Six interim failures fail before the fixes and pass after | `FAILURES.md`, `evals/results/` |
| Commitments are kept and repeated; forget requests are carried out | `tests/test_memory_duties.py` |
| A second product runs from a registry entry | `registry/products/readiness-check.json`, `RESULTS.md` |

## Known gaps
- Traces record every write, decision and model call, not every memory write; cost is in tokens, not money.
- One forecast only, scored once; nothing is learned from owner edits.
- Forget requests are recognised by fixed phrases.
- Not connected to the Sim Hours market; no run there yet.
- Only one agent uses a model. The one-or-several choice is not measured.
- Claims are checked by ID; the wording is safe only because code writes it from the registry.
- Discount and "cannot do" requests are caught by keywords; other wording depends on the model.
- The kill switch is tested in code; it has not been used by the real market.
- Product claims point at Week 2 files without a pinned commit.

## For the owner
Keep approval on templates and pilot orders until a real run shows the replies are read correctly. The main risk is
a request worded in a way neither the keywords nor the model recognises.
