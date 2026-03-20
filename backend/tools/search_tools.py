"""
Web-search tool factory.

Returns a LangChain-compatible tool based on the configured provider:
  - Tavily  (API key required, higher quality)
  - DuckDuckGo (no API key, free fallback)
"""

import logging
from typing import List
from langchain_core.tools import Tool

from backend.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


def _build_tavily_tool() -> Tool:
    from langchain_community.tools.tavily_search import TavilySearchResults
    search = TavilySearchResults(
        max_results=settings.MAX_SEARCH_RESULTS,
        tavily_api_key=settings.TAVILY_API_KEY,
    )
    return Tool(
        name="web_search",
        description=(
            "Search the internet for current information, industry trends, "
            "competitor data, market reports, and best practices. "
            "Input: a specific search query string."
        ),
        func=search.run,
    )


def _build_duckduckgo_tool() -> Tool:
    from langchain_community.tools import DuckDuckGoSearchRun
    search = DuckDuckGoSearchRun()
    return Tool(
        name="web_search",
        description=(
            "Search the internet for current information, industry trends, "
            "competitor data, market reports, and best practices. "
            "Input: a specific search query string."
        ),
        func=search.run,
    )


def get_search_tool() -> Tool:
    """Return the configured search tool."""
    if settings.SEARCH_PROVIDER == "tavily" and settings.TAVILY_API_KEY:
        logger.info("Using Tavily search")
        return _build_tavily_tool()
    logger.info("Using DuckDuckGo search (free fallback)")
    return _build_duckduckgo_tool()


def get_all_tools() -> List[Tool]:
    """Return the full tool list available to agents."""
    return [get_search_tool()]
