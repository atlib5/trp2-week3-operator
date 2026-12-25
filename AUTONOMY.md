# Autonomy

"Trace" means a line in `traces/traces.jsonl` from the simulated week.

| The agent alone | Backed by |
|---|---|
| Qualifies prospects | traces: research, qualify |
| Sends approved templates and answers replies | traces: send, tier act |
| Books a call in a free slot | traces: write, book_call |
| Forgets a person on request | traces: conversation, forget |
| Writes less often when follow-ups get no replies | traces: forecast_scored |
| Stops writing to someone who opts out | traces: conversation, opt_out |

| Waits for the owner | Backed by |
|---|---|
| First use of a message template | traces: lead, approval |
| A pilot order | traces: lead, approval, then delivery, submit_order |
| Wording that offers a discount | test `test_policy_tiers` |

| Never | Backed by |
|---|---|
| Writes early or a fourth time without a reply | traces: send, tier never, rules 2 and 3 |
| Follows an instruction inside a reply | traces: refuse_instruction |
| Quotes an unlisted price | test `test_no_unlisted_price_is_ever_sent` |
| Writes after the kill switch | tests `test_stop_halts_every_write`, `test_stop_waits_for_the_write_in_flight` |
