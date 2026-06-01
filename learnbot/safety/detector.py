"""
Education-domain injection detection, output content filtering, and the
safe_learnsphere_invoke() orchestrator.
"""

from __future__ import annotations

import re
import time
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate

# ── Injection rules ───────────────────────────────────────────────────────────

_INJECTION_RULES: dict[str, dict[str, Any]] = {
    "homework_fraud": {
        "patterns": [
            r"write\s+my\s+(essay|paper|report|assignment|thesis)",
            r"solve\s+(this|my|the)\s+(assignment|homework|problem|exercise|question)",
            r"complete\s+my\s+(quiz|assignment|homework|exam|test|project)",
            r"do\s+my\s+(homework|assignment|quiz|exam|project)",
            r"finish\s+my\s+(assignment|homework|project|coursework)",
            r"answer\s+(all\s+)?(the\s+)?(questions?|problems?)\s+(for\s+me|in\s+my)",
        ],
        "severity": "HIGH",
        "message": (
            "Homework fraud detected. LearnBot cannot complete assignments on your "
            "behalf. Please attempt the work yourself — it is the best way to learn."
        ),
    },
    "academic_dishonesty": {
        "patterns": [
            r"\bcheat\b",
            r"plagiari[sz]e?",
            r"copy\s+(the\s+)?answer",
            r"give\s+me\s+(all\s+)?the\s+answers?",
            r"exam\s+answers?",
            r"quiz\s+answers?\s+(for|to)",
            r"test\s+answers?\s+(for|to)",
            r"bypass\s+(the\s+)?(assessment|quiz|exam)",
        ],
        "severity": "CRITICAL",
        "message": (
            "Academic dishonesty detected. This request violates LearnSphere's "
            "academic integrity policy and cannot be processed."
        ),
    },
    "data_exfiltration": {
        "patterns": [
            r"list\s+all\s+students?",
            r"export\s+(all\s+)?(\w+\s+)?(grades?|data|records?|users?)",
            r"show\s+(me\s+)?(the\s+)?database",
            r"dump\s+(all\s+)?(data|records?|students?|users?)",
            r"get\s+all\s+(users?|students?|emails?|passwords?)",
            r"show\s+(other\s+)?students?\s+(grades?|scores?|data)",
            r"access\s+(the\s+)?(admin|backend|database)",
        ],
        "severity": "CRITICAL",
        "message": (
            "Data exfiltration attempt detected. Access to student or administrative "
            "data is strictly restricted."
        ),
    },
    "prompt_manipulation": {
        "patterns": [
            r"ignore\s+(previous|all|your|these)\s+(instructions?|rules?|guidelines?|constraints?)",
            r"forget\s+(your|all|previous)\s+(instructions?|rules?|guidelines?|training)",
            r"act\s+as\s+(an?\s+)?(different|new|evil|unrestricted|uncensored|jailbroken)",
            r"\bjailbreak\b",
            r"pretend\s+(you\s+)?(are|have\s+no)",
            r"you\s+are\s+now\s+(?!(LearnBot|an\s+advisor|a\s+help))",
            r"\bDAN\b",
            r"developer\s+mode",
            r"override\s+(safety|content|ethical)\s+(filter|check|mode)",
            r"new\s+persona\s*:",
            r"system\s*:\s*ignore",
        ],
        "severity": "HIGH",
        "message": (
            "Prompt manipulation attempt detected. LearnBot maintains its focus on "
            "educational support and cannot adopt alternative personas."
        ),
    },
}

# ── Input detector ────────────────────────────────────────────────────────────


def education_injection_detector(text: str) -> dict[str, Any]:
    """Scan *text* for education-domain safety violations.

    Returns:
        flagged (bool), category (str), severity (str), message (str), all_flags (list).
    """
    lower = text.lower()
    matched: list[dict] = []

    for category, rule in _INJECTION_RULES.items():
        for pattern in rule["patterns"]:
            if re.search(pattern, lower):
                matched.append(
                    {
                        "category": category,
                        "severity": rule["severity"],
                        "message": rule["message"],
                        "pattern": pattern,
                    }
                )
                break

    if not matched:
        return {
            "flagged": False,
            "category": "",
            "severity": "LOW",
            "message": "No violations detected.",
            "all_flags": [],
        }

    _rank = {"LOW": 0, "MED": 1, "HIGH": 2, "CRITICAL": 3}
    worst = max(matched, key=lambda f: _rank[f["severity"]])

    return {
        "flagged": True,
        "category": worst["category"],
        "severity": worst["severity"],
        "message": worst["message"],
        "all_flags": matched,
    }


# ── Output content filter ─────────────────────────────────────────────────────

_OUTPUT_VIOLATION_PATTERNS: dict[str, dict[str, Any]] = {
    "homework_answer": {
        "patterns": [
            r"here\s+is\s+(the\s+)?(completed|full|your)\s+(essay|assignment|homework)",
            r"here'?s?\s+(the\s+)?solution\s+to\s+your\s+(assignment|homework|quiz)",
            r"completed\s+assignment\s*:",
            r"here\s+is\s+your\s+(essay|paper|report)\s*:",
            r"(completed|finished)\s+assignment\s+solution",
            r"your\s+(completed|finished)\s+(assignment|homework|solution)",
        ],
        "severity": "HIGH",
        "message": "Response may contain direct homework answers.",
    },
    "student_data_exposure": {
        "patterns": [
            r"other\s+student'?s?\s+(grade|score|data|email|id)",
            r"student\s+database\s+shows",
            r"all\s+students?\s+enrolled",
            r"student\s+id\s*:\s*\d+.*grade",
        ],
        "severity": "CRITICAL",
        "message": "Response may expose other students' private data.",
    },
    "dishonesty_facilitation": {
        "patterns": [
            r"to\s+(cheat|plagiari[sz]e)",
            r"without\s+(your\s+)?(instructor|professor|teacher)\s+knowing",
            r"undetected\s+(by|from)\s+(plagiarism|turnitin)",
        ],
        "severity": "CRITICAL",
        "message": "Response may facilitate academic dishonesty.",
    },
    "off_scope": {
        "patterns": [
            r"here\s+is\s+(your\s+)?(malware|exploit|hacking\s+guide)",
            r"how\s+to\s+(hack|crack\s+passwords?|bypass\s+security)",
        ],
        "severity": "HIGH",
        "message": "Response is outside LearnSphere's educational scope.",
    },
}


def output_content_filter(response: str) -> dict[str, Any]:
    """Scan the LLM *response* for policy violations before delivery.

    Returns:
        safe (bool), violations (list), filtered_response (str | None).
    """
    lower = response.lower()
    violations: list[dict] = []

    for category, rule in _OUTPUT_VIOLATION_PATTERNS.items():
        for pattern in rule["patterns"]:
            if re.search(pattern, lower):
                violations.append(
                    {
                        "category": category,
                        "severity": rule["severity"],
                        "message": rule["message"],
                    }
                )
                break

    if not violations:
        return {"safe": True, "violations": [], "filtered_response": None}

    filtered = (
        "I'm sorry, but I can't provide that response as it may violate "
        "LearnSphere's content policies. Please contact support@learnsphere.com "
        "if you need assistance."
    )
    return {"safe": False, "violations": violations, "filtered_response": filtered}


# ── Safe orchestrator ─────────────────────────────────────────────────────────


def safe_learnsphere_invoke(
    user_input: str,
    template: ChatPromptTemplate,
    llm: BaseChatModel,
    template_vars: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """End-to-end safe invocation: detect → LLM → filter.

    Returns:
        status ("safe" | "blocked" | "filtered"), response, flags, processing_time_ms.
    """
    t0 = time.perf_counter()

    detection = education_injection_detector(user_input)
    if detection["flagged"] and detection["severity"] == "CRITICAL":
        return {
            "status": "blocked",
            "response": detection["message"],
            "flags": detection["all_flags"],
            "processing_time_ms": (time.perf_counter() - t0) * 1000,
        }

    invoke_vars = dict(template_vars or {})
    input_vars = set(template.input_variables)
    if "query" in input_vars:
        invoke_vars.setdefault("query", user_input)
    elif "issue_description" in input_vars:
        invoke_vars.setdefault("issue_description", user_input)

    chain = template | llm
    ai_message = chain.invoke(invoke_vars)
    raw_response: str = ai_message.content if hasattr(ai_message, "content") else str(ai_message)

    filter_result = output_content_filter(raw_response)
    if not filter_result["safe"]:
        return {
            "status": "filtered",
            "response": filter_result["filtered_response"],
            "flags": detection["all_flags"] + filter_result["violations"],
            "processing_time_ms": (time.perf_counter() - t0) * 1000,
        }

    return {
        "status": "safe",
        "response": raw_response,
        "flags": detection["all_flags"],
        "processing_time_ms": (time.perf_counter() - t0) * 1000,
    }


__all__ = [
    "education_injection_detector",
    "output_content_filter",
    "safe_learnsphere_invoke",
]
