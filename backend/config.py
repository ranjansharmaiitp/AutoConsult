"""
Centralised configuration — reads from environment variables.
Copy .env.example → .env and fill in your keys before running.
"""

import os
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # ── LLM Provider ────────────────────────────────────────────────────────
    # Set LLM_PROVIDER to "groq" (free) or "openai"
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "groq")

    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # ── Web Search ───────────────────────────────────────────────────────────
    # Tavily is preferred (better results); DuckDuckGo is used as free fallback
    TAVILY_API_KEY: str = os.getenv("TAVILY_API_KEY", "")
    SEARCH_PROVIDER: str = os.getenv("SEARCH_PROVIDER", "duckduckgo")  # "tavily" | "duckduckgo"
    MAX_SEARCH_RESULTS: int = int(os.getenv("MAX_SEARCH_RESULTS", "5"))

    # ── FastAPI ──────────────────────────────────────────────────────────────
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    API_RELOAD: bool = os.getenv("API_RELOAD", "true").lower() == "true"

    # ── Agent behaviour ──────────────────────────────────────────────────────
    AGENT_TEMPERATURE: float = float(os.getenv("AGENT_TEMPERATURE", "0.3"))
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "4096"))


@lru_cache()
def get_settings() -> Settings:
    return Settings()
