"""
LangChain @tool functions for LearnSphere's LMS operations.
Data is read from Postgres when DATABASE_URL is configured; falls back to the
bundled mock catalogue otherwise (so unit tests need no running database).
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import Any

from langchain_core.tools import tool

from learnbot.db import queries as _db


@tool
def get_course_info(course_id: str) -> dict[str, Any]:
    """Retrieve detailed information about a LearnSphere course.

    Args:
        course_id: The unique course identifier (e.g. 'CS101', 'ML301', 'AI601').

    Returns:
        dict with title, description, prerequisites, modules, duration_weeks,
        difficulty, instructor, rating, enrolled_count, price_usd, certificate.

    Raises:
        ValueError: If course_id does not exist in the catalogue.

    Example:
        >>> get_course_info("ML301")
        {'title': 'Machine Learning Fundamentals', 'difficulty': 'Intermediate', ...}
    """
    cid = course_id.upper().strip()
    course = _db.fetch_course(cid)
    if course is None:
        from learnbot.db._mock_data import COURSE_CATALOG
        available = ", ".join(sorted(COURSE_CATALOG.keys())) if not _db._use_db() else "see catalog"
        raise ValueError(f"Course '{cid}' not found. Available courses: {available}")
    return course


@tool
def check_enrollment_status(student_id: str, course_id: str) -> dict[str, Any]:
    """Check a student's enrollment and progress in a specific course.

    Args:
        student_id: The student's unique identifier (e.g. 'STU001').
        course_id: The course identifier (e.g. 'CS201').

    Returns:
        dict with active (bool), completion_pct, certificate_date, grade, enrolled_date.
        If not enrolled, returns active=False with an explanatory message.

    Raises:
        ValueError: If course_id is not a recognised course.

    Example:
        >>> check_enrollment_status("STU001", "CS101")
        {'active': True, 'completion_pct': 100.0, 'certificate_date': '2025-03-15', ...}
    """
    cid = course_id.upper().strip()
    sid = student_id.upper().strip()

    if not _db.course_exists(cid):
        raise ValueError(f"Course '{cid}' is not a valid course ID.")

    record = _db.fetch_enrollment(sid, cid)
    if record is None:
        return {
            "active": False,
            "message": f"Student {sid} is not enrolled in {cid}.",
            "completion_pct": 0.0,
            "certificate_date": None,
        }
    return record


@tool
def create_support_ticket(
    issue_description: str,
    student_id: str,
    category: str = "Technical",
) -> dict[str, Any]:
    """Create a support ticket in LearnSphere's help-desk system.

    Args:
        issue_description: A clear description of the problem the student faces.
        student_id: The student's unique identifier.
        category: One of Technical | Billing | Content | Account | Performance.

    Returns:
        dict with ticket_id, priority, category, estimated_resolution, status.

    Raises:
        ValueError: If category is not one of the allowed values.

    Example:
        >>> create_support_ticket("Cannot access ML301 videos", "STU002", "Technical")
        {'ticket_id': 'TKT-...', 'priority': 'MED', ...}
    """
    valid_categories = {"Technical", "Billing", "Content", "Account", "Performance"}
    if category not in valid_categories:
        raise ValueError(f"category must be one of {valid_categories}, got '{category}'")

    lower = issue_description.lower()
    if any(kw in lower for kw in ["cannot access", "locked out", "payment failed", "charged twice"]):
        priority, resolution = "HIGH", "4-8 hours"
    elif any(kw in lower for kw in ["slow", "not loading", "error", "broken", "missing"]):
        priority, resolution = "MED", "24-48 hours"
    else:
        priority, resolution = "LOW", "3-5 business days"

    ticket: dict[str, Any] = {
        "ticket_id": f"TKT-{uuid.uuid4().hex[:8].upper()}",
        "student_id": student_id,
        "issue_description": issue_description,
        "priority": priority,
        "category": category,
        "status": "OPEN",
        "created_at": date.today().isoformat(),
        "estimated_resolution": resolution,
        "summary": issue_description[:120],
    }

    _db.insert_ticket(ticket)
    return {k: v for k, v in ticket.items() if k != "issue_description"}


@tool
def get_faq_answer(query: str) -> dict[str, Any]:
    """Look up an answer in LearnSphere's FAQ knowledge base.

    Args:
        query: The student's question or topic keywords.

    Returns:
        dict with answer (str), confidence (HIGH|MED|LOW), related_articles (list).

    Example:
        >>> get_faq_answer("how do I reset my password")
        {'answer': 'To reset your password...', 'confidence': 'HIGH', ...}
    """
    result = _db.fetch_faq(query)
    if result is None:
        return {
            "answer": (
                "I don't have a specific FAQ entry for that question. "
                "Please contact support@learnsphere.com for personalised assistance."
            ),
            "confidence": "LOW",
            "related_articles": [],
        }
    return result


__all__ = [
    "get_course_info",
    "check_enrollment_status",
    "create_support_ticket",
    "get_faq_answer",
]
