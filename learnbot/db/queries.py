"""
Data-access layer.

When DATABASE_URL is set, all reads/writes go to Postgres (via connection.py).
Without DATABASE_URL (local unit tests, no Docker) the module falls back to the
bundled mock catalogue in _mock_data.py — same data, zero infrastructure.
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import Any

from learnbot.db.connection import DATABASE_URL


def _use_db() -> bool:
    return bool(DATABASE_URL)


# ── Courses ───────────────────────────────────────────────────────────────────

def fetch_course(course_id: str) -> dict[str, Any] | None:
    if _use_db():
        return _pg_fetch_course(course_id)
    from learnbot.db._mock_data import COURSE_CATALOG
    return COURSE_CATALOG.get(course_id)


def course_exists(course_id: str) -> bool:
    if _use_db():
        from learnbot.db.connection import get_cursor
        with get_cursor() as cur:
            cur.execute("SELECT 1 FROM courses WHERE course_id = %s", (course_id,))
            return cur.fetchone() is not None
    from learnbot.db._mock_data import COURSE_CATALOG
    return course_id in COURSE_CATALOG


def _pg_fetch_course(course_id: str) -> dict[str, Any] | None:
    from learnbot.db.connection import get_cursor
    with get_cursor() as cur:
        cur.execute(
            "SELECT course_id, title, description, duration_weeks, difficulty, "
            "instructor, rating, enrolled_count, price_usd, certificate "
            "FROM courses WHERE course_id = %s",
            (course_id,),
        )
        row = cur.fetchone()
        if row is None:
            return None

        cur.execute(
            "SELECT prerequisite_id FROM course_prerequisites WHERE course_id = %s",
            (course_id,),
        )
        prerequisites = [r["prerequisite_id"] for r in cur.fetchall()]

        cur.execute(
            "SELECT module_name FROM course_modules WHERE course_id = %s "
            "ORDER BY module_number",
            (course_id,),
        )
        modules = [r["module_name"] for r in cur.fetchall()]

    return {
        "title": row["title"],
        "description": row["description"],
        "prerequisites": prerequisites,
        "modules": modules,
        "duration_weeks": row["duration_weeks"],
        "difficulty": row["difficulty"],
        "instructor": row["instructor"],
        "rating": float(row["rating"]),
        "enrolled_count": row["enrolled_count"],
        "price_usd": float(row["price_usd"]),
        "certificate": row["certificate"],
    }


# ── Enrollments ───────────────────────────────────────────────────────────────

def fetch_enrollment(student_id: str, course_id: str) -> dict[str, Any] | None:
    if _use_db():
        return _pg_fetch_enrollment(student_id, course_id)
    from learnbot.db._mock_data import ENROLLMENT_DB
    return ENROLLMENT_DB.get((student_id, course_id))


def _pg_fetch_enrollment(student_id: str, course_id: str) -> dict[str, Any] | None:
    from learnbot.db.connection import get_cursor
    with get_cursor() as cur:
        cur.execute(
            "SELECT active, completion_pct, certificate_date, grade, enrolled_date "
            "FROM enrollments WHERE student_id = %s AND course_id = %s",
            (student_id, course_id),
        )
        row = cur.fetchone()
    if row is None:
        return None
    return {
        "active": row["active"],
        "completion_pct": float(row["completion_pct"]),
        "certificate_date": str(row["certificate_date"]) if row["certificate_date"] else None,
        "grade": row["grade"],
        "enrolled_date": str(row["enrolled_date"]),
    }


# ── FAQ ───────────────────────────────────────────────────────────────────────

def fetch_faq(query: str) -> dict[str, Any] | None:
    """Return the best-matching FAQ entry for *query*, or None if no match."""
    if _use_db():
        return _pg_fetch_faq(query)
    from learnbot.db._mock_data import FAQ_DB
    return _score_faq(query, FAQ_DB)


def _score_faq(query: str, faq_db: dict) -> dict[str, Any] | None:
    lower = query.lower()
    best_key: str | None = None
    best_score = 0
    for key, entry in faq_db.items():
        score = sum(1 for kw in entry["keywords"].split() if kw in lower)
        if score > best_score:
            best_score, best_key = score, key
    if best_key is None or best_score == 0:
        return None
    entry = faq_db[best_key]
    confidence = "HIGH" if best_score >= 2 else "MED"
    return {
        "answer": entry["answer"],
        "confidence": confidence,
        "related_articles": entry["related_articles"],
    }


def _pg_fetch_faq(query: str) -> dict[str, Any] | None:
    from learnbot.db.connection import get_cursor
    with get_cursor() as cur:
        cur.execute("SELECT faq_key, keywords, answer FROM faq_entries")
        entries = {row["faq_key"]: dict(row) for row in cur.fetchall()}

        cur.execute(
            "SELECT faq_key, array_agg(article_ref) AS articles FROM faq_related_articles "
            "GROUP BY faq_key"
        )
        articles = {row["faq_key"]: row["articles"] for row in cur.fetchall()}

    for key in entries:
        entries[key]["related_articles"] = articles.get(key, [])

    return _score_faq(query, entries)


# ── Support tickets ────────────────────────────────────────────────────────────

def insert_ticket(ticket: dict[str, Any]) -> None:
    if not _use_db():
        return  # no-op in mock mode; ticket is returned directly to caller
    from learnbot.db.connection import get_cursor
    with get_cursor() as cur:
        cur.execute(
            """INSERT INTO support_tickets
               (ticket_id, student_id, issue_description, category, priority,
                status, created_at, estimated_resolution, summary)
               VALUES (%(ticket_id)s, %(student_id)s, %(issue_description)s,
                       %(category)s, %(priority)s, %(status)s, %(created_at)s,
                       %(estimated_resolution)s, %(summary)s)""",
            {
                "ticket_id": ticket["ticket_id"],
                "student_id": ticket["student_id"],
                "issue_description": ticket.get("issue_description", ""),
                "category": ticket["category"],
                "priority": ticket["priority"],
                "status": ticket.get("status", "OPEN"),
                "created_at": ticket.get("created_at", date.today().isoformat()),
                "estimated_resolution": ticket.get("estimated_resolution", ""),
                "summary": ticket.get("summary", "")[:120],
            },
        )
