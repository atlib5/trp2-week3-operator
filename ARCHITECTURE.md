# Architecture

## Path of an event
Sim Hours (relay) -> front door (`frontdoor.py`: five tools, saved answers, kill switch) -> LangGraph
(`graph.py`: routing, a save point after each step) -> agent step (`agents.py`) -> policy (`policy.py`) ->
write gate (`gate.py`: kill switch, one record per send) -> market.

**Not yet connected:** the relay records events and answers "ignored". Agents have run only against `sim/market.py`.

## Agents
| Agent | Does | Uses the model |
|---|---|---|
| Lead | Starts work on a tick, asks for template approval, handles owner decisions and changes, warns about the goal | no |
| Research | Picks a product for a prospect from its budget | no |
| Outreach | First message and follow-ups | no |
| Conversation | Understands replies, answers, books calls, asks for pilot approval | yes, to label a reply |
| Pilot delivery | Orders an approved pilot, informs the customer | no |

## One agent or several
Only one step needs a model, so this is closer to one model-using agent with rule-based specialists than to five
independent agents. The split keeps each job's records and triggers separate. I have not measured it against a
single agent.

## Choices and what they cost
- The model labels a reply; code writes the message from registry entries. Claims and prices stay backed; wording
  is stiff and unusual questions get a general answer.
- LangGraph for routing and resuming; rules, send record and memory are my own, because a resumed step runs again.
- One event at a time. Simple and safe; a slow model call delays the next event.
- SQLite files. No server to run; one machine only.

## Resume and repeats
A repeated event returns the first answer. An unfinished one resumes from its last save point. A send is recorded
before it is made: if it may have happened it is not repeated; if it was definitely refused it can be retried.

## Policy tiers
act: send, book. approve: new template, pilot order, discount wording. never: the rules in `RULES.md`.
Owner notices are sent for discount requests, impossible requests and injected instructions.

## Adding things
A product is a new file in `registry/products/`; an owner rule about prices is a registry change. A new rule of
another kind or a new specialist needs code. Agent entries describe agents; only the context size and source list
of the conversation agent are read by the code.
