"""
ROI Agent
---------
Estimates the financial impact of the proposed strategic recommendations:
  - Cost-Benefit Analysis
  - ROI calculation (1-year and 3-year)
  - Net Present Value (NPV)
  - Payback Period
  - Implementation cost breakdown
  - Risk-adjusted return scenarios (Base / Optimistic / Pessimistic)
"""

import logging
from langchain_core.messages import HumanMessage, SystemMessage

from backend.config import get_settings
from backend.graph.state import ConsultState
from backend.agents._llm_factory import get_llm

logger = logging.getLogger(__name__)
settings = get_settings()

SYSTEM_PROMPT = """You are a Senior Financial Analyst and Management Consultant specialising in business case development and ROI modelling.

Your task is to estimate the financial impact of the strategic recommendations.

Instructions:
1. Build a structured financial analysis including:
   a) **Implementation Costs** — one-time and recurring (people, technology, process)
   b) **Expected Benefits** — quantified revenue uplift, cost savings, efficiency gains
   c) **ROI Calculation** — formula: (Net Benefit / Total Cost) × 100
   d) **NPV Estimate** — using a 10% discount rate over 3 years
   e) **Payback Period** — months to break even
   f) **Risk-Adjusted Scenarios:**
      - Pessimistic (30% below base)
      - Base Case (most likely)
      - Optimistic (20% above base)

2. Use the provided budget range as an anchor for cost estimates
3. Use industry benchmarks from the research data to justify benefit assumptions
4. Be realistic — consulting clients distrust overly optimistic projections

Output format (Markdown with tables):
## Executive Financial Summary
## Implementation Cost Breakdown (Table)
## Expected Benefits & Value Drivers (Table)
## ROI Analysis
## NPV & Payback Period
## Scenario Analysis (Pessimistic / Base / Optimistic Table)
## Key Financial Assumptions
## Risk Factors Affecting ROI

Use markdown tables for all financial data. Show all calculations transparently.
"""


def run_roi_agent(state: ConsultState) -> dict:
    """Execute the ROI Agent and return updated state fields."""
    llm = get_llm()

    user_query = f"""
Estimate the financial impact and ROI for the following strategic initiative:

**Problem Statement:** {state["problem_statement"]}

**Context:**
- Industry: {state["industry"]}
- Company Size: {state["company_size"]}
- Challenge Type: {state["challenge_type"]}
- Budget Range: {state["budget_range"]}
- Timeline: {state["timeline"]}

**Research Data:**
{state.get("research_data", "No research data available")}

**Strategic Recommendations (from Framework Agent):**
{state.get("frameworks_analysis", "No framework analysis available")}

Please build a detailed ROI model and financial business case for the top strategic recommendations.
"""

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_query),
    ]

    response = llm.invoke(messages)
    roi_output = response.content

    logger.info("ROI Agent completed successfully")

    return {
        "roi_analysis": roi_output,
        "messages": [{"role": "roi_agent", "content": "ROI analysis completed"}],
    }
