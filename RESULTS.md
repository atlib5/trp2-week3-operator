# Results: simulated sales week (28 days, 30 invented teams)

The replies and owner decisions are scripted by me. These show behaviour under the rules, not sales ability.

| Measure | With the model (free tier) |
|---|---|
| Goal: 4 qualified calls booked | 5 |
| Messages sent | 69 |
| Pilots ordered | 2 |
| End states | 5 booked, 2 ordered, 2 opted out, 2 declined, 2 no fit, 1 handed to owner; the rest still open |
| Owner notices | 4 |
| Model calls / failed / tokens | 20 / 0 / 14,595 (about 520 tokens per simulated day) |
| Billed cost | free tier |

Per agent: all model use is the conversation agent.

From a run without the model (same message and booking counts): 5 approvals asked and given (3 templates, 2 pilots),
0 refused; sends blocked by follow-up limits are in the traces as tier never. Claims sent: `h-contract` 27,
`r-checks` 5, `h-run` 3, `h-approval` 3; their evidence files are in `registry/products/`.

The pilot channel in the simulation is a fake. No order has reached the Week 2 harness.

Recovery: in `tests/test_resume.py`, a crash mid-tick and a crash after a send repeat no message.
