# Operator agent (TRP2 Week 3)

A sales operator for the products in `registry/`: it replies to prospects from evidence, books calls, orders pilots
and stops when told.

    uv sync
    cp .env.example .env                          # relay key, and a model key if you want one
    uv run --extra dev pytest -q
    uv run python scripts/run_relay.py            # Sim Hours: leave running, then start a run
    uv run python -m sim.week                     # own simulated four-week sales week
    uv run python -m evals.run <label>            # eval cases, 3 runs each
    uv run python scripts/export_simhours.py      # copy Sim Hours records into traces/ and evidence/

## Two paths, one set of safeguards
| | Own simulated market | Sim Hours market |
|---|---|---|
| Code | `graph.py` (LangGraph), `agents.py`, `registry/agents/` | `simhours.py` |
| Shared | front door, write gate, kill switch, memory, traces, opt-out detection | the same |

The Sim Hours path was built during the market week. It does **not** run through LangGraph or the agent registry.

## Credits and authorship
Frameworks: LangGraph, httpx. The relay loop is adapted from my Week 2 harness. The Sim Hours path
(`simhours.py`, its tests, and these documents) was written with an AI assistant (Claude) from my run records;
I ran the tests and the Sim Hours runs. Model: the free-tier model set in `.env`, used only to choose evidence lines
on the Sim Hours path and to label replies in the simulation.
