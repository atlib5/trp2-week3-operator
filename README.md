# Operator agent (Week 3): front door

    uv sync
    cp .env.example .env        # put your relay key in SIMHOURS_RELAY_KEY
    uv run --extra dev pytest -q
    uv run python scripts/run_relay.py     # leave running, then press Check health and Check contract

What exists: the five operator@1.0.0 tools, saved answers for repeats, the kill switch, a
write gate (nothing is written after a stop; an uncertain write is never resent) and the relay loop.
Also: registries (registry/), OFFER.md, RULES.md, scoped memory, the policy check and the readiness check product.
Also: five agents, the model connection and a simulated market of 30 teams (`uv run python -m sim.week`).
Not yet: the connection to the Sim Hours market tools, so the relay still records events and answers "ignored".

LangGraph (`operator_agent/graph.py`) routes each event to an agent and saves progress after every step, one
prospect at a time, so a crashed task resumes where it stopped. Rules, the kill switch, the no-repeat send record
and memory are our own code. Approvals do not use LangGraph's pause; they arrive as events.

How messages are written: the model only says what a reply means; code writes the message from registry entries.
This keeps claims and prices backed, at the cost of stiffer wording.

The simulated market's replies and owner decisions are scripted by me. Its results show that rules hold,
not that real buyers would buy. The delivery channel in it is a fake, not the Week 2 harness.

The relay loop is adapted from my Week 2 harness. It assumes the operator relay uses the same
message shape; this has not been run against Sim Hours.

data/ holds the run's records (world_tools.json lists the market's tools) and the world token. Never commit it.
