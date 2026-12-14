"""Production LangChain batch enrichment pipeline using PeopleSearch.im prepaid API credits.

Calls live 24/7 /api/v1/tools/company-intel (1 credit/domain; misses refunded) for contacts,
270+ tech stack signatures, MX/SPF/DMARC, RDAP WHOIS age, and open ATS job boards.

Setup:
  pip install requests langchain-core
  export PEOPLESEARCH_API_KEY="sk_sift_..."  # Get key + prepaid packs ($19-$299) at https://peoplesearch.im/developers
"""
import os
import requests
from langchain_core.tools import tool

API_BASE = "https://peoplesearch.im/api/v1"


@tool
def enrich_company_domain(domain: str) -> dict:
    """Enrich a company domain with contacts, 270+ tech stack, WHOIS age, email DNS, and open ATS jobs (1 credit)."""
    key = os.environ["PEOPLESEARCH_API_KEY"]
    res = requests.get(
        f"{API_BASE}/tools/company-intel",
        params={"domain": domain},
        headers={"Authorization": f"Bearer {key}"},
        timeout=30,
    )
    res.raise_for_status()
    return res.json()


if __name__ == "__main__":
    for target in ["stripe.com", "linear.app", "shopify.com"]:
        data = enrich_company_domain.invoke({"domain": target})
        print(target, "->", data.get("summary", data))
