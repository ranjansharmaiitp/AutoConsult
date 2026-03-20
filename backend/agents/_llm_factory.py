"""
LLM Factory
-----------
Returns the configured LLM instance (Groq or OpenAI).
Called by every agent so provider switching is a single env-var change.
"""

from functools import lru_cache
from langchain_core.language_models.chat_models import BaseChatModel

from backend.config import get_settings

settings = get_settings()


@lru_cache()
def get_llm() -> BaseChatModel:
    """Return a cached LLM instance based on LLM_PROVIDER config."""
    if settings.LLM_PROVIDER == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=settings.AGENT_TEMPERATURE,
            max_tokens=settings.MAX_TOKENS,
        )

    # Default: Groq (free tier, very fast)
    from langchain_groq import ChatGroq
    return ChatGroq(
        model=settings.GROQ_MODEL,
        api_key=settings.GROQ_API_KEY,
        temperature=settings.AGENT_TEMPERATURE,
        max_tokens=settings.MAX_TOKENS,
    )
