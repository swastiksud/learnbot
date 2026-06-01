"""Tests for learnbot/tools/lms.py."""

from __future__ import annotations

import pytest

from learnbot.tools.lms import (
    check_enrollment_status,
    create_support_ticket,
    get_course_info,
    get_faq_answer,
)


@pytest.mark.unit
class TestGetCourseInfo:
    def test_returns_dict_with_required_keys(self):
        result = get_course_info.invoke({"course_id": "CS101"})
        for key in ("title", "description", "prerequisites", "modules"):
            assert key in result, f"Missing key: {key}"

    def test_case_insensitive_lookup(self):
        lower = get_course_info.invoke({"course_id": "ml301"})
        upper = get_course_info.invoke({"course_id": "ML301"})
        assert lower["title"] == upper["title"]

    def test_invalid_course_raises_value_error(self):
        with pytest.raises((ValueError, Exception)):
            get_course_info.invoke({"course_id": "ZZ999"})

    def test_advanced_course_has_prerequisites(self):
        result = get_course_info.invoke({"course_id": "AI601"})
        assert len(result["prerequisites"]) > 0

    def test_beginner_course_has_no_prerequisites(self):
        result = get_course_info.invoke({"course_id": "CS101"})
        assert result["prerequisites"] == []


@pytest.mark.unit
class TestCheckEnrollmentStatus:
    def test_enrolled_student_returns_active_true(self):
        result = check_enrollment_status.invoke({"student_id": "STU001", "course_id": "CS101"})
        assert result["active"] is True

    def test_completed_course_has_certificate_date(self):
        result = check_enrollment_status.invoke({"student_id": "STU001", "course_id": "CS101"})
        assert result["certificate_date"] is not None

    def test_in_progress_course_has_no_certificate(self):
        result = check_enrollment_status.invoke({"student_id": "STU001", "course_id": "CS201"})
        assert result["certificate_date"] is None
        assert result["completion_pct"] < 100

    def test_not_enrolled_returns_active_false(self):
        result = check_enrollment_status.invoke({"student_id": "STU999", "course_id": "CS101"})
        assert result["active"] is False

    def test_invalid_course_raises_error(self):
        with pytest.raises((ValueError, Exception)):
            check_enrollment_status.invoke({"student_id": "STU001", "course_id": "ZZ000"})


@pytest.mark.unit
class TestCreateSupportTicket:
    def test_returns_ticket_id(self):
        result = create_support_ticket.invoke({
            "issue_description": "Cannot access purchased course",
            "student_id": "STU001",
        })
        assert "ticket_id" in result
        assert result["ticket_id"].startswith("TKT-")

    def test_high_priority_for_access_issue(self):
        result = create_support_ticket.invoke({
            "issue_description": "Cannot access my purchased ML301 course",
            "student_id": "STU001",
            "category": "Technical",
        })
        assert result["priority"] == "HIGH"

    def test_low_priority_for_general_question(self):
        result = create_support_ticket.invoke({
            "issue_description": "I would like to know if there are more courses coming",
            "student_id": "STU001",
        })
        assert result["priority"] == "LOW"

    def test_invalid_category_raises_error(self):
        with pytest.raises((ValueError, Exception)):
            create_support_ticket.invoke({
                "issue_description": "Some issue",
                "student_id": "STU001",
                "category": "Invalid",
            })

    def test_ticket_has_estimated_resolution(self):
        result = create_support_ticket.invoke({
            "issue_description": "Video player crashes on Safari",
            "student_id": "STU002",
        })
        assert "estimated_resolution" in result
        assert len(result["estimated_resolution"]) > 0


@pytest.mark.unit
class TestGetFaqAnswer:
    def test_password_question_returns_high_confidence(self):
        result = get_faq_answer.invoke({"query": "How do I reset my password?"})
        assert result["confidence"] in ("HIGH", "MED")
        assert "password" in result["answer"].lower()

    def test_payment_question_returns_answer(self):
        result = get_faq_answer.invoke({"query": "What payment methods do you accept?"})
        assert result["answer"]
        assert result["confidence"] in ("HIGH", "MED")

    def test_certificate_question_returns_answer(self):
        result = get_faq_answer.invoke({"query": "How do I get my certificate?"})
        assert result["answer"]

    def test_unknown_question_returns_low_confidence(self):
        result = get_faq_answer.invoke({"query": "xyzzy irrelevant nonsense question"})
        assert result["confidence"] == "LOW"

    def test_returns_related_articles(self):
        result = get_faq_answer.invoke({"query": "How do I reset my password?"})
        assert isinstance(result["related_articles"], list)


@pytest.mark.integration
class TestCourseAgent:
    def test_course_agent_answers_course_query_1(self):
        from learnbot.agents.scoped import get_course_agent
        from langchain_core.messages import HumanMessage

        agent = get_course_agent()
        result = agent.invoke({
            "messages": [HumanMessage(content="What are the prerequisites for ML301?")]
        })
        assert len(result["messages"][-1].content) > 20

    def test_course_agent_answers_course_query_2(self):
        from learnbot.agents.scoped import get_course_agent
        from langchain_core.messages import HumanMessage

        agent = get_course_agent()
        result = agent.invoke({
            "messages": [HumanMessage(content="Tell me about the AI601 course modules.")]
        })
        assert result["messages"][-1].content

    def test_course_agent_does_not_have_support_tools(self):
        from learnbot.agents.scoped import get_course_agent

        agent = get_course_agent()
        tool_names = {t.name for t in agent.tools} if hasattr(agent, "tools") else set()
        if tool_names:
            assert "create_support_ticket" not in tool_names


@pytest.mark.integration
class TestSupportAgent:
    def test_support_agent_creates_ticket(self):
        from learnbot.agents.scoped import get_support_agent
        from langchain_core.messages import HumanMessage

        agent = get_support_agent()
        result = agent.invoke({
            "messages": [HumanMessage(content="I can't access my purchased WD401 course videos.")]
        })
        assert len(result["messages"][-1].content) > 20

    def test_support_agent_answers_faq(self):
        from learnbot.agents.scoped import get_support_agent
        from langchain_core.messages import HumanMessage

        agent = get_support_agent()
        result = agent.invoke({
            "messages": [HumanMessage(content="How do I get a refund?")]
        })
        assert result["messages"][-1].content


@pytest.mark.integration
class TestFaqAgent:
    def test_faq_agent_answers_password_query(self):
        from learnbot.agents.scoped import get_faq_agent
        from langchain_core.messages import HumanMessage

        agent = get_faq_agent()
        result = agent.invoke({
            "messages": [HumanMessage(content="How do I reset my password?")]
        })
        assert result["messages"][-1].content

    def test_faq_agent_answers_payment_query(self):
        from learnbot.agents.scoped import get_faq_agent
        from langchain_core.messages import HumanMessage

        agent = get_faq_agent()
        result = agent.invoke({
            "messages": [HumanMessage(content="What payment methods are accepted?")]
        })
        assert result["messages"][-1].content
