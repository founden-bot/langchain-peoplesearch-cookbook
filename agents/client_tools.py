"""Reusable LangChain-compatible tool functions for PeopleSearch.im."""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Any, Dict, List, Optional


class PeopleSearchHTTP:
    """Minimal zero-dependency client matching peoplesearch>=0.2.0 endpoints."""

    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://peoplesearch.im") -> None:
        self.api_key = (api_key if api_key is not None else os.environ.get("PEOPLESEARCH_API_KEY", "")).strip() or None
        self.base_url = base_url.rstrip("/")

    def _call(self, method: str, path: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        headers = {"Accept": "application/json", "User-Agent": "langchain-peoplesearch-cookbook/1.0"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        data = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(f"{self.base_url}{path}", data=data, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def search_people(self, query: str, limit: int = 5) -> Dict[str, Any]:
        return self._call("POST", "/api/v1/search", {"entity": "people", "query": query, "limit": limit})

    def deliver_people(self, query: str, count: int = 5, with_email: bool = True) -> Dict[str, Any]:
        return self._call("POST", "/api/v1/deliver", {"query": query, "count": count, "withEmail": with_email})

    def find_work_email(self, firstname: str, lastname: str, company_or_domain: str) -> Dict[str, Any]:
        return self._call(
            "POST",
            "/api/v1/tools",
            {"tool": "work-email-finder", "input": {"firstname": firstname, "lastname": lastname, "companyOrDomain": company_or_domain}},
        )

    def verify_email(self, email: str) -> Dict[str, Any]:
        return self._call("POST", "/api/v1/tools", {"tool": "email-verifier", "input": {"email": email}})

    def reverse_email_lookup(self, email: str) -> Dict[str, Any]:
        return self._call("POST", "/api/v1/tools", {"tool": "reverse-email-lookup", "input": {"email": email}})

    def check_credits(self) -> Dict[str, Any]:
        return self._call("GET", "/api/v1/credits")


def estimate_delivery_credits(count: int, with_email: bool = True) -> int:
    """Estimate maximum credits required (1 per profile + 1 per verified email found)."""
    return max(0, int(count)) * (2 if with_email else 1)


def filter_verified_contacts(profiles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return only profiles that carry a resolved work email address."""
    return [p for p in profiles if isinstance(p, dict) and p.get("email")]
