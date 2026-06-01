"""
Three scoped ReAct agents, each given only the tools relevant to its domain.
Agents are lazy singletons — instantiated on first call to avoid requiring
GEMINI_API_KEY at import time.
"""

from __future__ import annotations

import inspect
from functools import lru_cache

from langchain_core.messages import SystemMessage

from learnbot.config import get_llm
from learnbot.tools.lms import (
    check_enrollment_status,
    create_support_ticket,
    get_course_info,
    get_faq_answer,
)

# ── System prompts ────────────────────────────────────────────────────────────

_COURSE_AGENT_PROMPT = """\
You are an expert academic advisor for LearnSphere.

Your scope:
- Help students find and understand courses (use get_course_info)
- Check whether a student is enrolled or has completed a course (use check_enrollment_status)
- Recommend learning paths based on prerequisites and student goals

Rules:
- Always use the tools to look up accurate information — never fabricate course details.
- If a student asks something outside course advising, politely redirect them.
- Keep responses focused and actionable.
"""

_SUPPORT_AGENT_PROMPT = """\
You are a professional support agent for LearnSphere.

Your scope:
- Resolve technical and billing issues by creating support tickets (use create_support_ticket)
- Answer common platform questions (use get_faq_answer)

Rules:
- Always create a ticket when a student has an unresolved platform issue.
- Provide the ticket ID and estimated resolution time to the student.
- Use get_faq_answer for quick questions that don't require a ticket.
- Do not attempt to answer course curriculum questions — direct those to the course advisor.
"""

_FAQ_AGENT_PROMPT = """\
You are a fast, accurate FAQ assistant for LearnSphere.

Your scope:
- Answer frequently asked questions about the platform (use get_faq_answer)

Rules:
- Use get_faq_answer for every question — do not rely on memory alone.
- Give concise, direct answers.
- For complex or unresolved issues, advise the student to open a support ticket or
  contact support@learnsphere.com.
"""


# ── Agent factory ─────────────────────────────────────────────────────────────


def _build_agent(tools: list, system_prompt: str):
    from langgraph.prebuilt import create_react_agent

    llm = get_llm()
    sig = inspect.signature(create_react_agent)

    if "state_modifier" in sig.parameters:
        return create_react_agent(
            model=llm,
            tools=tools,
            state_modifier=SystemMessage(content=system_prompt),
        )
    return create_react_agent(model=llm, tools=tools, prompt=system_prompt)


# ── Lazy singletons ────────────────────────────────────────────────────────────


@lru_cache(maxsize=1)
def get_course_agent():
    """Course agent: get_course_info + check_enrollment_status."""
    return _build_agent(
        tools=[get_course_info, check_enrollment_status],
        system_prompt=_COURSE_AGENT_PROMPT,
    )


@lru_cache(maxsize=1)
def get_support_agent():
    """Support agent: create_support_ticket + get_faq_answer."""
    return _build_agent(
        tools=[create_support_ticket, get_faq_answer],
        system_prompt=_SUPPORT_AGENT_PROMPT,
    )


@lru_cache(maxsize=1)
def get_faq_agent():
    """FAQ agent: get_faq_answer only."""
    return _build_agent(
        tools=[get_faq_answer],
        system_prompt=_FAQ_AGENT_PROMPT,
    )


__all__ = ["get_course_agent", "get_support_agent", "get_faq_agent"]
