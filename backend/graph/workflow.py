"""
LangGraph Workflow Orchestrator for AutoConsult
Builds and compiles the multi-agent StateGraph.

Flow:  START → research → framework → roi → report → END
       With error-handling conditional edges at each step.
"""

import logging
from langgraph.graph import StateGraph, START, END

from backend.graph.state import ConsultState
from backend.agents.research_agent import run_research_agent
from backend.agents.framework_agent import run_framework_agent
from backend.agents.roi_agent import run_roi_agent
from backend.agents.report_agent import run_report_agent

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Node wrappers — thin error-catching shells around each agent function
# ---------------------------------------------------------------------------

def research_node(state: ConsultState) -> dict:
    logger.info("🔍 Research Agent starting...")
    try:
        result = run_research_agent(state)
        return {
            **result,
            "current_step": "framework",
            "steps_completed": state.get("steps_completed", []) + ["research"],
        }
    except Exception as e:
        logger.error(f"Research Agent failed: {e}")
        return {"error": f"Research Agent failed: {str(e)}", "current_step": "error"}


def framework_node(state: ConsultState) -> dict:
    logger.info("📊 Framework Agent starting...")
    try:
        result = run_framework_agent(state)
        return {
            **result,
            "current_step": "roi",
            "steps_completed": state.get("steps_completed", []) + ["framework"],
        }
    except Exception as e:
        logger.error(f"Framework Agent failed: {e}")
        return {"error": f"Framework Agent failed: {str(e)}", "current_step": "error"}


def roi_node(state: ConsultState) -> dict:
    logger.info("💰 ROI Agent starting...")
    try:
        result = run_roi_agent(state)
        return {
            **result,
            "current_step": "report",
            "steps_completed": state.get("steps_completed", []) + ["roi"],
        }
    except Exception as e:
        logger.error(f"ROI Agent failed: {e}")
        return {"error": f"ROI Agent failed: {str(e)}", "current_step": "error"}


def report_node(state: ConsultState) -> dict:
    logger.info("📝 Report Agent starting...")
    try:
        result = run_report_agent(state)
        return {
            **result,
            "current_step": "complete",
            "steps_completed": state.get("steps_completed", []) + ["report"],
        }
    except Exception as e:
        logger.error(f"Report Agent failed: {e}")
        return {"error": f"Report Agent failed: {str(e)}", "current_step": "error"}


# ---------------------------------------------------------------------------
# Conditional router: skip to END if an error occurred
# ---------------------------------------------------------------------------

def route_or_error(next_node: str):
    """Returns a routing function that either continues or terminates on error."""
    def _route(state: ConsultState) -> str:
        if state.get("error"):
            return END
        return next_node
    return _route


# ---------------------------------------------------------------------------
# Graph builder
# ---------------------------------------------------------------------------

def build_graph():
    """Build and compile the AutoConsult agent graph."""
    graph = StateGraph(ConsultState)

    # Register nodes
    graph.add_node("research", research_node)
    graph.add_node("framework", framework_node)
    graph.add_node("roi", roi_node)
    graph.add_node("report", report_node)

    # Entry point
    graph.add_edge(START, "research")

    # Conditional edges with error short-circuit
    graph.add_conditional_edges("research",  route_or_error("framework"))
    graph.add_conditional_edges("framework", route_or_error("roi"))
    graph.add_conditional_edges("roi",       route_or_error("report"))
    graph.add_edge("report", END)

    return graph.compile()


# Singleton compiled graph (imported by FastAPI)
autoconsult_graph = build_graph()
