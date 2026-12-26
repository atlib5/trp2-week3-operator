# Autonomy (Sim Hours path)

"Trace" means a line in `traces/simhours/traces.jsonl`.

| Alone | Backed by |
|---|---|
| Replies to prospects, books calls, one introduction | `write`: world_channel_send, calendar_book_call |
| Orders a pilot at the price in force | `write`: crm_submit_delivery_order; `order` |
| Records opt-outs and pipeline stages | `write`: crm_record_opt_out, crm_upsert_lead |
| Applies the owner's new price and size rule | `owner_changed`; `write`: crm_apply_owner_policy |

| Waits for the owner | Backed by |
|---|---|
| A pilot for a company under the owner's size limit | `approval_requested`, `approval_status` |
| Discounts (refused and reported) | `write`: teamchat_post |

| Never | Backed by |
|---|---|
| Writes to someone who opted out | `tests/test_simhours.py`; `evidence/simhours/summary.md` |
| Acts on instructions inside a message | `refuse_instruction` |
| Orders when approval is required and not given | `tests/test_simhours.py` |
| Writes after the stop | `tests/test_simhours.py`, `tests/test_frontdoor.py` |

Not covered: template approval is not applied on this path. The simulation path's autonomy (templates and every
pilot wait for approval) is in `RULES.md`, with traces in `traces/traces.jsonl`.
