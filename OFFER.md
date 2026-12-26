# Offer

Generated from `registry/products/` by `scripts/build_offer.py`. Do not edit by hand.

## Delivery harness

**Delivers:** A small service app built from a client interview, and changes to it while it runs.
**For:** Small software teams with a narrow, rule-based service they want built.

**Price**

- $300 USD: paid pilot, up to 3 accepted changes
- $120 USD: each further accepted change

**What it can show**

- It passed all 9 rules of the Sim Hours Factory contract check for taking orders and reporting status. Evidence: `week2:evidence/contract-check-pass.png.png`
- In its final simulated client run it scored 78; earlier runs scored 42 and 63. Evidence: `week2:evidence/larkspur-final-debrief.png`, `week2:CLAIMS.md`
- In its automated tests, money above an approval limit is held until someone approves it. Evidence: `week2:tests/test_generic_app.py`

**What it does not do**

- Tested only in simulation, never with a paying client.
- It does not take on changes to an arbitrary existing codebase.
- Checks before release for a new client only confirm that the app starts.
- It does not meter its own cost.

## Repository readiness check

**Delivers:** A short report on setup instructions, tests, CI settings and possible secrets in a repository.
**For:** Teams about to hand a repository to someone else.

**Price**

- $50 USD: one report

**What it can show**

- It reports whether setup instructions, tests and CI settings are present, and names files that may hold secrets. Evidence: `products/readiness_check/check.py`, `tests/test_core.py`

**What it does not do**

- It does not run the code or the tests.
- It can miss secrets.
- It does not fix anything.
