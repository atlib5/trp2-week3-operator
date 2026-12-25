"""uv run python scripts/run_relay.py   (needs SIMHOURS_RELAY_KEY in .env)"""
import logging
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

from operator_agent.agents import Operator
from operator_agent.frontdoor import FrontDoor
from operator_agent.mcp import McpClient
from operator_agent.relay import DEFAULT_RELAY_URL, RelayWorker
from operator_agent.simhours import SimHoursHandler, SimWorld

load_dotenv(ROOT / ".env")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
key = os.environ.get("SIMHOURS_RELAY_KEY") or sys.exit("Set SIMHOURS_RELAY_KEY in .env")
relay = McpClient(os.environ.get("SIMHOURS_RELAY_URL", DEFAULT_RELAY_URL), key)
world = SimWorld()
handler = SimHoursHandler(Operator(world, str(ROOT / "data")), world)
RelayWorker(relay, FrontDoor(str(ROOT / "data"), handler=handler)).run_forever()
