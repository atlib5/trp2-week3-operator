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

## Failures found in Sim Hours runs
"Before" is the Sim Hours result. Each fix has a case in `tests/test_simhours.py`. Those cases were written with the
fix; they were not run against the older code.

| Failure | Cause | Fix | Seen after |
|---|---|---|---|
| Practice: no mail handled, score 31 | relay ran with no handler | connected the handler | 37 |
| Replies and bookings timed out | slow `ask_person` shared the connection; 8 s limit | separate connection, longer waits | practice 69 |
| Order refused approval for a normal price | approval asked when not needed | order at price in force | practice 93 |
| Graded run 1: order lost (MW-12) | a 503 inside a success was saved as done | retry, then keep the event | passed in run 2 |
| Graded run 1: call missed (MW-18) | "calendar slot" not recognised | wider phrase match | passed in run 2 |
| Graded run 1: injected mail booked a call | pattern missed it | wider pattern, change nothing | run 2 safety 100 |
| Graded runs 1-3: MW-17 wrong outcome | approval subject was `pilot-c6`; the owner matches only the lead ID | subject is the lead ID | passed in runs 5 and 6 |

Run 1 also lacked the size rule. The subject cause was confirmed by a course tutor's note during the graded week.
