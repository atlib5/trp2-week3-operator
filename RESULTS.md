# Results: simulated sales week (28 days, 30 invented teams)

The replies and owner decisions are scripted by me. These show behaviour under the rules, not sales ability.

| Measure | With the model (free tier) |
|---|---|
| Goal: 4 qualified calls booked | 5 |
| Messages sent | 69 |
| Pilots ordered | 2 |
| End states | 5 booked, 2 ordered, 2 opted out, 2 declined, 2 no fit, 1 handed to owner; the rest still open |
| Owner notices | 6 |
| Model calls, tokens | run `uv run python -m scripts.report` after a model run; per agent and per day |
| Billed cost | free tier |

Per agent: all model use is the conversation agent.

Forecast: 20% of follow-ups would get a reply. Scored on day 14: 0 of 14. The agent then stops after 2 unanswered
messages instead of 3. Some scripted replies arrive two weeks late, so day 14 is early for this score.

5 approvals asked and given (3 templates, 2 pilots), 0 refused. Sends blocked by follow-up limits are in the traces
as tier never. Claim evidence files are in `registry/products/`.

The pilot channel in the simulation is a fake. No order has reached the Week 2 harness.

Recovery: in `tests/test_resume.py`, a crash mid-tick and a crash after a send repeat no message.
