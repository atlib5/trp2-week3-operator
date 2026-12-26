# Context

## Sim Hours path
One model call exists: choosing evidence lines for a question that no rule handles.

| Goes in | Source | Size |
|---|---|---|
| Numbered `ev-` entries | evidence policy page | the page's entries |
| The prospect's message, marked as data | the event | first 800 characters |

Kept out: other prospects, prices, owner rules, history. The model returns line numbers only and writes no text.
All other roles are code and read the values they need.

| Shared fact | One source |
|---|---|
| Pilot price | owner-change value if received, else the owner brief page |
| Claims | evidence page |
| Opt-out | prospect memory, mirrored to the pipeline record |
| Company size | pipeline record |
| Approval conditions | written rules, owner brief, owner answers |

No history goes to the model, so there is no compaction on this path. Pending approvals and placed orders are stored.

## Simulation path, conversation agent
| Goes in | Source | Size |
|---|---|---|
| Open commitments, first so a size cut cannot drop them | memory, work | |
| This prospect's memory and last 8 thread entries | memory, prospect | |
| The product's limits and claims | registry | |
| The reply, marked as data | event | first 2,000 characters |

Cut at 12,000 characters. The thread is trimmed to 8 entries, not summarised.

## Memory
Scopes: prospect, work, business. Each entry has a source and a time; a newer one replaces the older. Separate per run.
