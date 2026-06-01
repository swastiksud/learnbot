from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY: str = os.environ.get("OPENAI_API_KEY", "")
TAVILY_API_KEY: str = os.environ.get("TAVILY_API_KEY", "")

PLATFORM_NAME: str = "LearnSphere"
OPENAI_MODEL: str = "gpt-4o-mini"
MAX_AGENT_ITERATIONS: int = 5


def get_llm(temperature: float = 0.2):
    from langchain_openai import ChatOpenAI

    if not OPENAI_API_KEY:
        raise EnvironmentError("OPENAI_API_KEY is not set in environment / .env")

    return ChatOpenAI(
        model=OPENAI_MODEL,
        openai_api_key=OPENAI_API_KEY,
        temperature=temperature,
    )
