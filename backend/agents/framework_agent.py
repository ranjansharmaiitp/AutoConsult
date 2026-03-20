"""
Framework Agent
---------------
Applies strategic consulting frameworks to the researched problem:
  - SWOT Analysis
  - Porter's Five Forces
  - McKinsey 7S Framework (where applicable)
  - BCG Growth-Share Matrix (where applicable)
  - Root Cause Analysis (5 Whys / Fishbone)
  - Strategic Options Matrix
"""

import logging
from langchain_core.messages import HumanMessage, SystemMessage

from backend.config import get_settings
from backend.graph.state import ConsultState
from backend.agents._llm_factory import get_llm

logger = logging.getLogger(__name__)
settings = get_settings()

SYSTEM_PROMPT = """You are a Senior Management Consultant at a Big-4 firm with 20 years of experience applying strategic frameworks to solve complex business problems.

Your task is to analyse the given business problem and research using proven consulting frameworks.

Instructions:
1. Apply ALL of the following frameworks (where relevant):
   a) SWOT Analysis — Strengths, Weaknesses, Opportunities, Threats
   b) Porter's Five Forces — Competitive intensity analysis
   c) Root Cause Analysis — 5 Whys or Ishikawa (Fishbone) diagram
   d) Strategic Options Matrix — List 3-5 strategic options with pros/cons
   e) McKinsey 7S (if organisational transformation is involved)
   f) BCG Matrix (if portfolio/product decisions are involved)

2. For each framework:
   - Populate every dimension with specific, contextual insights
   - Draw from the research data provided
   - Link findings back to the original problem

3. End with a "Strategic Recommendations" section with your top 3 prioritised recommendations

Output format (use Markdown):
## SWOT Analysis
## Porter's Five Forces
## Root Cause Analysis
## Strategic Options (3-5 Options with Pros/Cons)
## Strategic Recommendations (Top 3, prioritised)

Be analytical, structured, and actionable. Every point should be backed by the research data.
"""


def run_framework_agent(state: ConsultState) -> dict:
    """Execute the Framework Agent and return updated state fields."""
    llm = get_llm()

    user_query = f"""
Apply strategic consulting frameworks to the following business problem:

**Problem Statement:** {state["problem_statement"]}

**Context:**
- Industry: {state["industry"]}
- Company Size: {state["company_size"]}
- Challenge Type: {state["challenge_type"]}
- Budget Range: {state["budget_range"]}
- Timeline: {state["timeline"]}

**Research Data (from Research Agent):**
{state.get("research_data", "No research data available")}

Please apply all relevant frameworks and produce a comprehensive strategic analysis.
"""

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_query),
    ]

    response = llm.invoke(messages)
    framework_output = response.content

    logger.info("Framework Agent completed successfully")

    return {
        "frameworks_analysis": framework_output,
        "messages": [{"role": "framework_agent", "content": "Framework analysis completed"}],
    }
