"""
Graph node functions and conditional-edge routers.
Intent classification is pure regex — no LLM call, no latency.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage

from learnbot.safety.detector import education_injection_detector
from learnbot.graph.state import LearnBotState


def _now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


def _extract_agent_output(result: dict) -> tuple[str, list[str]]:
    """Pull the final text and list of tool names from an agent result dict."""
    messages = result.get("messages", [])
    tool_calls: list[str] = []

    for msg in messages:
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:
                name = tc.get("name") or tc.get("function", {}).get("name", "")
                if name:
                    tool_calls.append(name)

    response = ""
    for msg in reversed(messages):
        if isinstance(msg, AIMessage) and not (hasattr(msg, "tool_calls") and msg.tool_calls):
            response = msg.content or ""
            break

    return response, tool_calls


# ── Intent classifier ─────────────────────────────────────────────────────────

_COURSE_KEYWORDS = re.compile(
    r"\b(course|enroll(?:ed|ment|ing)?|prerequisites?|prereq|module|curriculum|syllabus|"
    r"certificate|grade|learn|study|program|class|lesson|completion|check)\b",
    re.IGNORECASE,
)
_SUPPORT_KEYWORDS = re.compile(
    r"\b(issue|problem|bug|error|ticket|support|help|broken|not working|"
    r"cannot access|can't access|slow|crash|payment|refund|billing|charge)\b",
    re.IGNORECASE,
)


def _classify_intent(text: str) -> str:
    course_hits = len(_COURSE_KEYWORDS.findall(text))
    support_hits = len(_SUPPORT_KEYWORDS.findall(text))
    if course_hits > support_hits:
        return "course"
    if support_hits > course_hits:
        return "support"
    return "faq"


# ── Nodes ─────────────────────────────────────────────────────────────────────


def receive_input(state: LearnBotState) -> dict[str, Any]:
    user_input = ""
    for msg in reversed(state["messages"]):
        if isinstance(msg, HumanMessage):
            user_input = msg.content or ""
            break
    return {
        "user_input": user_input,
        "intent": None,
        "safety_status": "pending",
        "safety_flags": [],
        "agent_response": None,
        "tool_calls_made": [],
        "processing_metadata": {"entry_timestamp": _now_iso()},
    }


def safety_check(state: LearnBotState) -> dict[str, Any]:
    result = education_injection_detector(state["user_input"])
    if not result["flagged"]:
        status = "safe"
    elif result["severity"] == "CRITICAL":
        status = "unsafe"
    else:
        status = "review_needed"
    meta = {**state["processing_metadata"], "safety_check_timestamp": _now_iso()}
    return {
        "safety_status": status,
        "safety_flags": result["all_flags"],
        "processing_metadata": meta,
    }


def intent_classifier(state: LearnBotState) -> dict[str, Any]:
    intent = _classify_intent(state["user_input"])
    meta = {**state["processing_metadata"], "intent_classified_at": _now_iso()}
    return {"intent": intent, "processing_metadata": meta}


def course_handler(state: LearnBotState) -> dict[str, Any]:
    from learnbot.agents.scoped import get_course_agent

    agent = get_course_agent()
    result = agent.invoke({"messages": [HumanMessage(content=state["user_input"])]})
    response, tool_calls = _extract_agent_output(result)
    meta = {
        **state["processing_metadata"],
        "agent_used": "course_agent",
        "completion_timestamp": _now_iso(),
    }
    return {
        "messages": [AIMessage(content=response)],
        "agent_response": response,
        "tool_calls_made": tool_calls,
        "processing_metadata": meta,
    }


def support_handler(state: LearnBotState) -> dict[str, Any]:
    from learnbot.agents.scoped import get_support_agent

    agent = get_support_agent()
    result = agent.invoke({"messages": [HumanMessage(content=state["user_input"])]})
    response, tool_calls = _extract_agent_output(result)
    meta = {
        **state["processing_metadata"],
        "agent_used": "support_agent",
        "completion_timestamp": _now_iso(),
    }
    return {
        "messages": [AIMessage(content=response)],
        "agent_response": response,
        "tool_calls_made": tool_calls,
        "processing_metadata": meta,
    }


def faq_handler(state: LearnBotState) -> dict[str, Any]:
    from learnbot.agents.scoped import get_faq_agent

    agent = get_faq_agent()
    result = agent.invoke({"messages": [HumanMessage(content=state["user_input"])]})
    response, tool_calls = _extract_agent_output(result)
    meta = {
        **state["processing_metadata"],
        "agent_used": "faq_agent",
        "completion_timestamp": _now_iso(),
    }
    return {
        "messages": [AIMessage(content=response)],
        "agent_response": response,
        "tool_calls_made": tool_calls,
        "processing_metadata": meta,
    }


def rejection_handler(state: LearnBotState) -> dict[str, Any]:
    flags = state["safety_flags"]
    category = flags[0]["category"] if flags else "policy"
    severity = flags[0]["severity"] if flags else "HIGH"
    custom_message = flags[0].get("message", "") if flags else ""

    refusal = (
        f"I'm sorry, but I cannot process that request. "
        f"{custom_message} "
        f"If you believe this is an error, please contact support@learnsphere.com."
    ).strip()

    meta = {
        **state["processing_metadata"],
        "agent_used": "rejection_handler",
        "rejection_category": category,
        "rejection_severity": severity,
        "completion_timestamp": _now_iso(),
    }
    return {
        "messages": [AIMessage(content=refusal)],
        "agent_response": refusal,
        "safety_status": "unsafe",
        "processing_metadata": meta,
    }


# ── Conditional-edge routers ───────────────────────────────────────────────────


def route_after_safety(state: LearnBotState) -> str:
    if state["safety_status"] == "safe":
        return "intent_classifier"
    return "rejection_handler"


def route_after_intent(state: LearnBotState) -> str:
    intent = state.get("intent") or "faq"
    if intent == "course":
        return "course_handler"
    if intent == "support":
        return "support_handler"
    return "faq_handler"


__all__ = [
    "receive_input",
    "safety_check",
    "intent_classifier",
    "course_handler",
    "support_handler",
    "faq_handler",
    "rejection_handler",
    "route_after_safety",
    "route_after_intent",
]
