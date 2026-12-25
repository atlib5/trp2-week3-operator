"""Connects the agents to the Sim Hours world. So far only opt-outs; all other events write nothing."""
from .gate import Refused
from .mcp import McpClient
from .policy import is_opt_out


class SimWorld:
    records_opt_out = True

    def __init__(self, connect=McpClient):
        self.connect, self.client, self.session = connect, None, ("", "")
        self.wanted = ("", "")

    def use(self, url: str, token: str) -> None:
        self.wanted = (url, token)

    def call(self, tool: str, args: dict):
        if self.client is None or self.session != self.wanted:
            try:
                client = self.connect(*self.wanted, timeout=4)
                client.start()
            except Exception as e:          # nothing was sent, so it may be tried again
                raise Refused("could not connect to the world") from e
            self.client, self.session = client, self.wanted
        return self.client.tool(tool, args)


class SimHoursHandler:
    def __init__(self, operator, world: SimWorld):
        self.operator, self.world = operator, world

    def __call__(self, event: dict, door) -> str:
        mail = event.get("payload") or {}
        who = mail.get("from_person")
        if event.get("kind") != "mail.received" or not who:
            return "not wired yet; nothing written"
        text = next((t for t in (mail.get("body"), mail.get("subject")) if t and is_opt_out(t)), None)
        if text is None:
            return "not wired yet; nothing written"
        world = (door.store.get("run") or {}).get("world") or {}
        self.world.use(world.get("mcp_url", ""), world.get("operator_token", ""))
        payload = {"from": who, "text": text, "message_id": event["event_id"]}
        return self.operator({**event, "payload": payload}, door)
