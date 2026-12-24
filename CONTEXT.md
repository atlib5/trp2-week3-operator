# Context

Only the conversation agent calls the model. The other agents are code and read exactly the values they need.

## Conversation agent, one call per reply
| Goes in | Source | Size |
|---|---|---|
| This prospect's current memory, including the last 8 thread entries | memory, prospect scope | |
| The product's limits and claims | registry | |
| The reply, marked as data | the event | first 2,000 characters |

The memory and registry part is cut at 12,000 characters. Kept out: other prospects, prices, owner rules.
Written back: nothing by the model. Code writes status, thread and commitments.
No call is made for opt-outs, injected instructions, discount requests or requests matching "cannot do" keywords.

## One source per shared fact
Prices and claims: `registry/products/`, with a price change from the owner stored in business memory on top.
A prospect's history: prospect memory. Calls booked: work memory.

## Memory
Scopes: prospect, work, business. Every entry has a source and time; a newer one marks the older as replaced.
Memory is separate per run. `Memory.forget` removes a person's entries and keeps the opt-out; no agent step calls it.

## Compaction
The thread is trimmed to 8 entries; there is no summarising. Commitments are stored apart and are not lost, but they
are not yet added to the model's context.
