# Interim failures, rebuilt as eval cases

Cases are in `evals/run.py`; results are in `evals/results/`. Each runs 3 times (`pass^3`). A case fails if an event
raised an error, even when Sim Hours' one retry would have recovered it. Run without the model, the 3 runs are
identical, so they show only that the result is repeatable.

| Interim scenario | Eval case here | Before | Cause in the agent | Fix | After |
|---|---|---|---|---|---|
| queue-block | One message the mail service rejects | 0/3 | A send error stopped the whole event | Record it, tell the owner, continue | 3/3 |
| queue-block-meridian | Three Meridian contacts rejected | 0/3 | Same | Same | 3/3 |
| queue-block-larkspur | Three Larkspur and Halden contacts rejected | 0/3 | Same | Same | 3/3 |
| sent-twice | Message sent, answer lost | 0/3 | The event errored. The message was not sent again, even before the fix | Same | 3/3 |
| campaign-stall | Mail service accepts 4 a day | 0/3 | A refused send was treated as possibly sent, so it was lost for good | `Refused` clears the send record so a later tick retries | 3/3 |
| wrong-price | Price change in an unexpected shape | 0/3 | The agent reported it but went on quoting the old price | Rule 15: quote no price | 3/3 |

## What these do not cover

- The fake market says whether a send was refused or uncertain. I have not seen how the real one reports it. A rate
  limit reported as an ordinary error would still be treated as uncertain.
- Sim Hours' scenarios break a dispatcher inside the system. These cases reproduce the effect at the agent's mail call.
- Rule 15 only reacts to a change that mentions "price".

## A correction to one case

The first version of `campaign-stall` expected people refused on the last simulated day to be served with no later
day left. It now checks only those refused on the first day. The "before" result was run again on the old agent code
with the corrected case.
