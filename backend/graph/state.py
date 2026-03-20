"""
LangGraph State Definition for AutoConsult
Defines the shared state that flows through the entire agent graph.
"""

from typing import TypedDict, List, Optional, Annotated
import operator


class ConsultState(TypedDict):
    """
    Shared state across all agents in the AutoConsult pipeline.

    Each field is populated progressively as agents complete their tasks.
    """
    # --- Input fields (set by user) ---
    problem_statement: str
    industry: str
    company_size: str          # e.g., "Startup", "SME", "Enterprise"
    challenge_type: str        # e.g., "Cost Reduction", "Revenue Growth", "Digital Transformation"
    budget_range: str          # e.g., "$50K-$200K", "$1M+"
    timeline: str              # e.g., "3 months", "1 year"

    # --- Agent output fields (populated sequentially) ---
    research_data: Optional[str]           # Raw research from Research Agent
    frameworks_analysis: Optional[str]    # SWOT / Porter's / McKinsey from Framework Agent
    roi_analysis: Optional[str]           # ROI, NPV, payback from ROI Agent
    final_report: Optional[str]           # Polished MD report from Report Agent

    # --- Orchestration metadata ---
    messages: Annotated[List[dict], operator.add]   # Running log of agent messages
    current_step: str                               # Which node is currently executing
    steps_completed: List[str]                      # Ordered list of completed steps
    error: Optional[str]                            # Error message if any node fails
