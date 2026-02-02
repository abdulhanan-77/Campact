"""
OpenRouter config: get_llm_client() using OPENROUTER_API_KEY from config only.
No literal API key in this file.
"""

from __future__ import annotations

from backend.core.config import settings

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"


def get_llm_client(model_name: str | None = None, temperature: float = 0.1):
    """
    Return LangChain ChatOpenAI client configured for OpenRouter.
    Uses OPENROUTER_API_KEY and OPENROUTER_MODEL from settings (env only).
    Set OPENROUTER_MODEL in .env to use a smaller/faster model (e.g. anthropic/claude-3-5-haiku).
    """
    api_key = settings.openrouter_api_key
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY not set")
    try:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            base_url=OPENROUTER_BASE_URL,
            api_key=api_key,
            model=model_name or settings.openrouter_model,
            temperature=temperature,
        )
    except ImportError as e:
        raise RuntimeError("langchain_openai not installed") from e
