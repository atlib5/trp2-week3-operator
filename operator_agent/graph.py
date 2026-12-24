"""LangGraph decides which agent runs and saves progress after every step.

It does not enforce any rule: the policy check, the stop switch and the send record stay in our own code,
because a resumed step runs again from its start."""
import sqlite3
from typing import TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph


class State(TypedDict, total=False):
    event: dict
    todo: list
    new: int
    sent: int
    intent: str
    slot: str
    summary: str


def route(state: State) -> str:
    return {"tick": "lead_plan", "mail.received": "read_reply", "approval.decided": "approval",
            "delivery.updated": "delivery", "owner.changed": "owner_change"}.get(state["event"]["kind"], "ignore")


def build(op, path: str):
    g = StateGraph(State)
    for name in ("lead_plan", "research_outreach", "lead_report", "read_reply", "answer_reply",
                 "approval", "delivery", "owner_change", "ignore"):
        g.add_node(name, getattr(op, name))
    g.add_conditional_edges(START, route)
    more = lambda s: "research_outreach" if s.get("todo") else "lead_report"
    g.add_conditional_edges("lead_plan", lambda s: END if "summary" in s else more(s))
    g.add_conditional_edges("research_outreach", more)          # one prospect per step
    g.add_conditional_edges("read_reply", lambda s: END if "summary" in s else "answer_reply")
    for name in ("lead_report", "answer_reply", "approval", "delivery", "owner_change", "ignore"):
        g.add_edge(name, END)
    conn = sqlite3.connect(path, check_same_thread=False)
    return g.compile(checkpointer=SqliteSaver(conn))
