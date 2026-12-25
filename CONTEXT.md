# Context

Only the conversation agent calls the model. The other agents are code and read exactly the values they need.

## Conversation agent, one call per reply
| Goes in | Source | Size |
|---|---|---|
| Open commitments to this prospect (first, so the size cut cannot drop them) | memory, work scope | |
| This prospect's current memory, including the last 8 thread entries | memory, prospect scope | |
| The product's limits and claims | registry | |
| The reply, marked as data | the event | first 2,000 characters |

The memory and registry part is cut at 12,000 characters; the largest in the simulated week was about 2,200. Kept out: other prospects, prices, owner rules.
Written back: nothing by the model. Code writes status, thread and commitments.
No call is made for opt-outs, injected instructions, discount requests or requests matching "cannot do" keywords.

## One source per shared fact
Prices and claims: `registry/products/`, with a price change from the owner stored in business memory on top.
A prospect's history: prospect memory. Calls booked: work memory.

## Memory
Scopes: prospect, work, business. Every entry has a source and time; a newer one marks the older as replaced.
Memory is separate per run. A request to be forgotten removes the person's memory, commitments, message text in
traces, stored events and their saved graph steps, keeps the opt-out, and tells the owner.

## Compaction
The thread is trimmed to 8 entries; there is no summarising. Commitments are stored apart, given to the model, repeated
in later replies, and stop further outreach to that person.
