"""LangChain agent for live verified work email enrichment using PeopleSearch.im API.

Unfound work emails are refunded automatically to your prepaid credit balance.
Prepaid packs ($19-$299, valid for 12 months): https://peoplesearch.im/pricing
"""
import os
import requests
from langchain_core.tools import tool

API_BASE = "https://peoplesearch.im/api/v1"


@tool
def find_decision_makers_with_emails(query: str, count: int = 3) -> dict:
    """Search and unlock B2B decision makers with live-verified work emails (misses refunded)."""
    res = requests.post(
        f"{API_BASE}/deliver",
        json={"query": query, "count": count, "withEmail": True},
        headers={"Authorization": f"Bearer {os.environ['PEOPLESEARCH_API_KEY']}"},
        timeout=45,
    )
    res.raise_for_status()
    return res.json()
