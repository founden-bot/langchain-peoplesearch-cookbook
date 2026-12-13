"""FastAPI service wrapping PeopleSearch.im LangGraph prospecting and email lookup."""

from __future__ import annotations

from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from agents.client_tools import PeopleSearchHTTP
from agents.sdr_langgraph import run_sdr_pipeline

app = FastAPI(title="PeopleSearch.im LangChain Agent Service", version="1.0.0")


class ProspectRequest(BaseModel):
    query: str
    count: int = 5
    with_email: bool = True


class EnrichEmailRequest(BaseModel):
    firstname: str
    lastname: str
    company_or_domain: str


@app.post("/prospect")
def prospect(req: ProspectRequest):
    return run_sdr_pipeline(req.query, count=req.count, with_email=req.with_email)


@app.post("/enrich")
def enrich(req: EnrichEmailRequest):
    ps = PeopleSearchHTTP()
    if not ps.api_key:
        raise HTTPException(status_code=401, detail="Set PEOPLESEARCH_API_KEY from https://peoplesearch.im/developers")
    return ps.find_work_email(req.firstname, req.lastname, req.company_or_domain)
