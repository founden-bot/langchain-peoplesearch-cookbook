# LangChain and LangGraph PeopleSearch.im Cookbook

Production-ready LangChain and LangGraph B2B people search, LinkedIn enrichment, and live SMTP-verified work email agent templates powered by the official `peoplesearch` Python SDK (`pip install "peoplesearch[langchain]"`).

## What Is Included

1. `agents/sdr_langgraph.py`: Stateful LangGraph outbound SDR pipeline (free preview search -> credit budget guard -> profile & verified email delivery -> structured JSON prospect brief).
2. `agents/recruiting_agent.py`: LangChain tool-calling recruiting sourcer using `PeopleSearchToolkit` to find passive engineering and executive candidates with verified contact info.
3. `agents/fastapi_enrichment_service.py`: FastAPI microservice exposing `/enrich` and `/prospect` endpoints backed by PeopleSearch.im.
4. `tests/test_cookbook.py`: Offline unit test suite validating request schemas, credit guards, and tool bindings.

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env
# Add PEOPLESEARCH_API_KEY from https://peoplesearch.im/developers

python agents/sdr_langgraph.py "VP Engineering at Series B fintech startups in New York" --count 5
```

## Remote MCP Alternative

You can also connect LangChain MCP adapters directly to the hosted Streamable-HTTP MCP server at `https://peoplesearch.im/api/mcp` (17 tools including `people_search`, `find_people`, `find_work_email`, `verify_email`, and `reverse_email_lookup`).

## API Keys and Prepaid Stripe Credit Packs

1. Create a free account and generate an API key (`sk_sift_...`) at [peoplesearch.im/developers](https://peoplesearch.im/developers) (10 free credits included; preview search also works keyless).
2. Top up anytime with one-time prepaid Stripe credit packs at [peoplesearch.im/pricing](https://peoplesearch.im/pricing) (credits are valid for 12 months from purchase, zero seat fees, no required subscription):

| Pack | Price (One-Time) | Credits | Cost / Credit | Typical Output |
| :--- | :--- | :--- | :--- | :--- |
| Trial | $5 | 100 | $0.050 | ~50 full profiles with verified work emails |
| Starter | $19 | 500 | $0.038 | ~250 full profiles with verified work emails |
| Scale | $50 | 1,800 | $0.028 | ~900 full profiles with verified work emails |
| Agency | $150 | 5,600 | $0.027 | ~2,800 full profiles with verified work emails |

Optional monthly rollover plans ($19/mo for 600 credits, $49/mo for 1,800 credits, $149/mo for 6,000 credits) and pay-per-call HTTP 402 agent endpoints (x402 USDC on Base and Stripe MPP on Tempo USDC.e) are also available. Credits spent on work email lookups are automatically refunded if no verified address is found.

## Postman API Network & HTTP 402 Pay-Per-Call (x402 / Stripe MPP)

- **Public Postman Workspace (all 29 live endpoints):** [PeopleSearch.im on Postman API Network](https://www.postman.com/peoplesearchim/peoplesearch-im-people-search-email-finder-api/overview)
- **12 HTTP 402 Pay-Per-Call Endpoints (no API key or subscription):** [`/.well-known/x402.json`](https://peoplesearch.im/.well-known/x402.json) covers 6 instant company/domain intelligence endpoints ($0.01 to $0.02/call) plus 6 B2B people and verified email endpoints over Base USDC (x402) and Stripe MPP.
- **OpenAPI 3.1 Spec:** [`https://peoplesearch.im/openapi.json`](https://peoplesearch.im/openapi.json)
