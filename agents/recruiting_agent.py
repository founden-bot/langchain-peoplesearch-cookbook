"""LangChain Recruiting Agent using official PeopleSearchToolkit."""

from __future__ import annotations

import os


def create_recruiting_agent():
    from langchain_openai import ChatOpenAI
    from peoplesearch.langchain import PeopleSearchToolkit

    api_key = os.environ.get("PEOPLESEARCH_API_KEY")
    toolkit = PeopleSearchToolkit(api_key=api_key)
    tools = toolkit.get_tools()
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0).bind_tools(tools)
    return llm, tools


if __name__ == "__main__":
    llm, tools = create_recruiting_agent()
    print(f"Bound {len(tools)} PeopleSearch.im LangChain tools: {[t.name for t in tools]}")
