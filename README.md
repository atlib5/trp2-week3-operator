# Operator agent (Week 3): front door

    uv sync
    cp .env.example .env        # put your relay key in SIMHOURS_RELAY_KEY
    uv run --extra dev pytest -q
    uv run python scripts/run_relay.py     # leave running, then press Check health and Check contract

What exists: the five operator@1.0.0 tools, saved answers for repeats, the kill switch, a
write gate (nothing is written after a stop; an uncertain write is never resent) and the relay loop.
Also: registries (registry/), OFFER.md, RULES.md, scoped memory, the policy check and the readiness check product.
Not yet: the agents that use them, the model, the simulated prospects. Events are recorded and answered "ignored".

The relay loop is adapted from my Week 2 harness. It assumes the operator relay uses the same
message shape; this has not been run against Sim Hours.

data/ holds the run's records (world_tools.json lists the market's tools) and the world token. Never commit it.
