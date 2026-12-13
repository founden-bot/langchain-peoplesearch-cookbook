"""Stateful LangGraph B2B SDR Prospecting Pipeline for PeopleSearch.im.

Steps:
1. preview_icp: Runs a free keyless or authenticated /api/v1/search preview to verify total match count.
2. check_budget: Verifies account credits cover the requested delivery count (1 cr/profile + 1 cr/email).
3. deliver_leads: Calls /api/v1/deliver with withEmail=True and returns verified contacts.
"""

from __future__ import annotations

import argparse
import json
from typing import Any, Dict, List, TypedDict

from agents.client_tools import PeopleSearchHTTP, estimate_delivery_credits, filter_verified_contacts


class SDRState(TypedDict, total=False):
    query: str
    count: int
    with_email: bool
    total_matches: int
    estimated_credits: int
    balance: int
    budget_ok: bool
    profiles: List[Dict[str, Any]]
    verified_contacts: List[Dict[str, Any]]
    status: str


def run_sdr_pipeline(
    query: str,
    count: int = 5,
    with_email: bool = True,
    client: PeopleSearchHTTP | None = None,
) -> SDRState:
    ps = client or PeopleSearchHTTP()
    state: SDRState = {
        "query": query,
        "count": count,
        "with_email": with_email,
        "estimated_credits": estimate_delivery_credits(count, with_email),
    }

    # Node 1: Free preview search
    preview = ps.search_people(query, limit=min(count, 5))
    state["total_matches"] = int(preview.get("total", 0))
    if state["total_matches"] == 0:
        state["status"] = "no_matches"
        state["profiles"] = []
        state["verified_contacts"] = []
        return state

    # Node 2: Credit balance gate
    if not ps.api_key:
        state["budget_ok"] = False
        state["status"] = "preview_only_no_api_key"
        state["profiles"] = preview.get("results", [])
        state["verified_contacts"] = []
        return state

    credits_resp = ps.check_credits()
    balance = int(credits_resp.get("balance", 0))
    state["balance"] = balance
    if balance < state["estimated_credits"]:
        state["budget_ok"] = False
        state["status"] = "insufficient_credits_top_up_at_https://peoplesearch.im/pricing"
        state["profiles"] = []
        state["verified_contacts"] = []
        return state

    state["budget_ok"] = True

    # Node 3: Deliver unlocked profiles + verified emails
    delivered = ps.deliver_people(query, count=count, with_email=with_email)
    profiles = delivered.get("profiles", [])
    state["profiles"] = profiles
    state["verified_contacts"] = filter_verified_contacts(profiles)
    state["status"] = "completed"
    return state


def build_langgraph():
    """Compile the LangGraph StateGraph when langgraph is installed."""
    from langgraph.graph import END, START, StateGraph

    ps = PeopleSearchHTTP()

    def preview_node(state: SDRState) -> SDRState:
        res = ps.search_people(state["query"], limit=5)
        return {
            "total_matches": int(res.get("total", 0)),
            "estimated_credits": estimate_delivery_credits(state.get("count", 5), state.get("with_email", True)),
        }

    def deliver_node(state: SDRState) -> SDRState:
        if state.get("total_matches", 0) == 0:
            return {"profiles": [], "verified_contacts": [], "status": "no_matches"}
        res = ps.deliver_people(state["query"], count=state.get("count", 5), with_email=state.get("with_email", True))
        profiles = res.get("profiles", [])
        return {"profiles": profiles, "verified_contacts": filter_verified_contacts(profiles), "status": "completed"}

    graph = StateGraph(SDRState)
    graph.add_node("preview", preview_node)
    graph.add_node("deliver", deliver_node)
    graph.add_edge(START, "preview")
    graph.add_edge("preview", "deliver")
    graph.add_edge("deliver", END)
    return graph.compile()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run LangGraph B2B SDR pipeline on PeopleSearch.im")
    parser.add_argument("query", help="Plain-English ICP query")
    parser.add_argument("--count", type=int, default=5)
    parser.add_argument("--no-email", action="store_true")
    args = parser.parse_args()
    out = run_sdr_pipeline(args.query, count=args.count, with_email=not args.no_email)
    print(json.dumps(out, indent=2))
