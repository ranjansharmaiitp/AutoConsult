"""
Report Agent
------------
Synthesises all prior agent outputs into a polished, executive-ready
consulting report in Markdown format (suitable for PDF conversion).

Structure mirrors a real McKinsey / KPMG engagement deliverable.
"""

import logging
from langchain_core.messages import HumanMessage, SystemMessage

from backend.config import get_settings
from backend.graph.state import ConsultState
from backend.agents._llm_factory import get_llm

logger = logging.getLogger(__name__)
settings = get_settings()

SYSTEM_PROMPT = """You are the Engagement Manager at a top-tier management consulting firm tasked with writing the final deliverable for a client.

Your task is to synthesise research, framework analysis, and ROI data into a single, polished, executive-ready consulting report.

Report Requirements:
1. Professional tone — clear, concise, authoritative
2. Executive-friendly — key insights upfront (Pyramid Principle / MECE)
3. Data-driven — back every claim with evidence from the research
4. Actionable — every section leads to clear next steps
5. Visually structured — use headers, tables, bullet points, callout boxes

Required Sections (use exact headers):
---
# AutoConsult Report: [Problem Title]

## Executive Summary (250-300 words)
  - Problem overview, key findings, top 3 recommendations, expected ROI

## Problem Definition & Scope
  - Restated problem, scope boundaries, key stakeholders

## Market & Industry Analysis
  - Synthesised from research: market size, trends, competitive dynamics

## Strategic Analysis
  - Synthesised SWOT, Porter's Five Forces, Root Cause Analysis

## Strategic Options Evaluated
  - Table: Option | Description | Pros | Cons | Fit Score

## Recommended Solution & Implementation Roadmap
  - Recommended option with justification
  - Phased implementation plan (Phase 1/2/3 with timelines and owners)
  - Key milestones and success metrics (KPIs)

## Financial Business Case
  - Summarised ROI, NPV, payback period
  - Scenario table (Pessimistic / Base / Optimistic)

## Risk Assessment & Mitigation
  - Table: Risk | Likelihood | Impact | Mitigation Strategy

## Appendix: Detailed Data & Methodology

---

Make the report compelling enough that a C-suite executive would act on it immediately.
"""


def run_report_agent(state: ConsultState) -> dict:
    """Execute the Report Agent and return the final report."""
    llm = get_llm()

    user_query = f"""
Compile a comprehensive consulting report from the following inputs:

**Problem Statement:** {state["problem_statement"]}

**Context:**
- Industry: {state["industry"]}
- Company Size: {state["company_size"]}
- Challenge Type: {state["challenge_type"]}
- Budget Range: {state["budget_range"]}
- Timeline: {state["timeline"]}

**Research Findings:**
{state.get("research_data", "No research data available")}

**Strategic Framework Analysis:**
{state.get("frameworks_analysis", "No framework analysis available")}

**ROI & Financial Analysis:**
{state.get("roi_analysis", "No ROI analysis available")}

Please synthesise all of the above into a single, complete, executive-ready consulting report following the required structure.
"""

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_query),
    ]

    response = llm.invoke(messages)
    final_report = response.content

    logger.info("Report Agent completed successfully")

    return {
        "final_report": final_report,
        "messages": [{"role": "report_agent", "content": "Final report generated"}],
    }
