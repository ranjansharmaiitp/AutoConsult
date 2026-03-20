"""
Research Agent
--------------
Performs web research on the business problem:
  1. Industry landscape & trends
  2. Competitor benchmarks
  3. Common solutions / case studies
  4. Relevant statistics and market data

Uses a ReAct loop (LangGraph create_react_agent) with a web-search tool.
"""

import logging
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent

from backend.config import get_settings
from backend.tools.search_tools import get_all_tools
from backend.graph.state import ConsultState
from backend.agents._llm_factory import get_llm

logger = logging.getLogger(__name__)
settings = get_settings()

SYSTEM_PROMPT = """You are an expert business research analyst working for a top-tier management consulting firm (McKinsey / KPMG / BCG level).

Your task is to research a business problem and produce a comprehensive research brief.

Instructions:
1. Use the web_search tool to gather real, current data
2. Run at least 4-5 distinct searches covering:
   - Industry size, growth rate, and key trends
   - Top competitors and their strategies
   - Common solutions and case studies for similar problems
   - Relevant statistics, benchmarks, and KPIs
   - Regulatory or macroeconomic factors
3. Synthesise findings into a structured research brief

Output format (use Markdown headers):
## Industry Overview
## Market Trends & Opportunities
## Competitive Landscape
## Relevant Case Studies & Benchmarks
## Key Statistics & Data Points
## Critical Insights for This Problem

Be specific, data-driven, and cite sources where possible.
"""


def run_research_agent(state: ConsultState) -> dict:
    """Execute the Research Agent and return updated state fields."""
    llm = get_llm()
    tools = get_all_tools()

    agent = create_react_agent(llm, tools)

    user_query = f"""
Research the following business problem comprehensively:

**Problem Statement:** {state["problem_statement"]}

**Context:**
- Industry: {state["industry"]}
- Company Size: {state["company_size"]}
- Challenge Type: {state["challenge_type"]}
- Budget Range: {state["budget_range"]}
- Timeline: {state["timeline"]}

Please conduct thorough web research and produce a detailed research brief covering all relevant aspects.
"""

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_query),
    ]

    response = agent.invoke({"messages": messages})

    # Extract the last AI message content
    research_output = response["messages"][-1].content

    logger.info("Research Agent completed successfully")

    return {
        "research_data": research_output,
        "messages": [{"role": "research_agent", "content": "Research completed successfully"}],
    }
