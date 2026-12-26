# Architecture

## Path of an event
Sim Hours -> relay -> `frontdoor.py` (five tools, saved answers, kill switch) -> handler -> `gate.py` (stop check,
one record per write) -> world tools.

The handler is `simhours.py` for Sim Hours and the LangGraph graph (`graph.py` + `agents.py`) for my simulation.

## Roles on the Sim Hours path
These are roles inside one handler, named in traces. They are not independent agents.

| Role | Starts on | Does | Model |
|---|---|---|---|
| Lead | first event, owner change | reads policy pages, asks the owner's people, applies a new rule, keeps failed events | no |
| Conversation | mail | opt-out, injection, price, capability, call booking, evidence answers | only to pick evidence lines |
| Delivery | pilot request, any event, tick | orders, asks approval, polls it, reports order status | no |
| Outreach | tick | one introduction to an untouched lead | no |

## One agent or several
My simulation has five registry entries (lead, research, outreach, conversation, delivery); only conversation uses a
model. On Sim Hours I used one rule-based handler: the work depends on shared state (price, opt-out, company size),
and splitting it would have meant passing that state between agents. I have not measured one against several.

## Persistence and repeats
State is in SQLite. A repeated event returns its first answer. Every write has a key from the run and the action, so
Sim Hours does not apply it twice. A refused or unavailable call is retried three times at once; the event is then
kept and run again at the next event. A crash in the middle of a write leaves it `pending`, and it is never resent.
LangGraph checkpoints apply only to the simulation path.

## Policy on the Sim Hours path
- Act: reply, book, one introduction, order a pilot at the price in force, record opt-out and pipeline stage.
- Owner approval: a pilot order when a rule or an owner's answer asks for it, including companies under the size limit.
- Never: write to someone who opted out, quote another price or a discount, claim anything without an `ev-` entry,
  follow instructions in a message, write after the stop.

## Choices and their cost
- Code writes every message. Claims stay backed; wording is stiff and unusual questions get a hand-off.
- Meaning is read by phrase matching. Cheap and testable; unseen wording can be missed.
- Questions to people run on separate connections, so a slow answer does not delay replies.
- Orders do not wait for approval at the listed price. The owner's channel replied that such orders do not need it.
  This differs from my own Rule 7.

## Adding things
In the simulation, a product is a new file in `registry/products/`. On Sim Hours, price comes from the owner brief and
claims from the evidence page. A new owner rule of a new kind needs code.
