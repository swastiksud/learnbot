"""Tests for learnbot/prompts/templates.py."""

from __future__ import annotations

import pytest
from langchain_core.prompts import ChatPromptTemplate


@pytest.mark.unit
class TestTemplateStructure:
    def test_course_query_has_required_variables(self):
        from learnbot.prompts.templates import course_query_template

        assert isinstance(course_query_template, ChatPromptTemplate)
        vars_ = set(course_query_template.input_variables)
        assert {"platform_name", "current_date", "student_name", "query"}.issubset(vars_)

    def test_support_ticket_has_required_variables(self):
        from learnbot.prompts.templates import support_ticket_template

        vars_ = set(support_ticket_template.input_variables)
        assert {"platform_name", "current_date", "issue_description"}.issubset(vars_)

    def test_faq_template_has_required_variables(self):
        from learnbot.prompts.templates import general_faq_template

        vars_ = set(general_faq_template.input_variables)
        assert {"platform_name", "current_date", "query"}.issubset(vars_)

    def test_faq_system_contains_few_shot_examples(self):
        from learnbot.prompts.templates import general_faq_template

        content = str(general_faq_template.messages[0])
        assert "Example 1" in content
        assert "Example 2" in content
        assert "Example 3" in content

    def test_support_ticket_system_enforces_json_format(self):
        from learnbot.prompts.templates import support_ticket_template

        system_message = str(support_ticket_template.messages[0])
        assert "priority" in system_message.lower()
        assert "LOW" in system_message or "MED" in system_message

    def test_each_template_has_unique_system_message(self):
        from learnbot.prompts.templates import (
            course_query_template,
            general_faq_template,
            support_ticket_template,
        )

        s1 = str(course_query_template.messages[0])
        s2 = str(support_ticket_template.messages[0])
        s3 = str(general_faq_template.messages[0])
        assert s1 != s2
        assert s2 != s3
        assert s1 != s3


@pytest.mark.unit
class TestPartialTemplates:
    def test_partial_reduces_required_variables_course(self):
        from learnbot.prompts.templates import course_query_partial

        remaining = set(course_query_partial.input_variables)
        assert "platform_name" not in remaining
        assert "current_date" not in remaining
        assert {"student_name", "query"}.issubset(remaining)

    def test_partial_reduces_required_variables_support(self):
        from learnbot.prompts.templates import support_ticket_partial

        remaining = set(support_ticket_partial.input_variables)
        assert "platform_name" not in remaining
        assert "current_date" not in remaining
        assert "issue_description" in remaining

    def test_partial_reduces_required_variables_faq(self):
        from learnbot.prompts.templates import general_faq_partial

        remaining = set(general_faq_partial.input_variables)
        assert "platform_name" not in remaining
        assert "current_date" not in remaining
        assert "query" in remaining

    def test_partial_formats_correctly(self):
        from learnbot.prompts.templates import course_query_partial

        messages = course_query_partial.format_messages(
            student_name="Alice",
            query="What is CS101 about?",
        )
        assert "LearnSphere" in messages[0].content
        assert "CS101" in messages[1].content


@pytest.mark.integration
class TestTemplateInvocations:
    def test_course_query_invocation_1(self, llm):
        from learnbot.prompts.templates import course_query_partial

        response = (course_query_partial | llm).invoke(
            {"student_name": "Alice", "query": "What courses are available for beginners?"}
        )
        assert response.content

    def test_course_query_invocation_2(self, llm):
        from learnbot.prompts.templates import course_query_partial

        response = (course_query_partial | llm).invoke(
            {"student_name": "Bob", "query": "What are the prerequisites for ML301?"}
        )
        assert response.content

    def test_support_ticket_invocation_1(self, llm):
        from learnbot.prompts.templates import support_ticket_partial

        response = (support_ticket_partial | llm).invoke(
            {"issue_description": "I cannot access my purchased WD401 course."}
        )
        assert response.content
        assert "priority" in response.content.lower()

    def test_support_ticket_invocation_2(self, llm):
        from learnbot.prompts.templates import support_ticket_partial

        response = (support_ticket_partial | llm).invoke(
            {"issue_description": "The video player freezes every 30 seconds on Chrome."}
        )
        assert response.content

    def test_faq_invocation_1(self, llm):
        from learnbot.prompts.templates import general_faq_partial

        response = (general_faq_partial | llm).invoke({"query": "How do I reset my password?"})
        assert response.content

    def test_faq_invocation_2(self, llm):
        from learnbot.prompts.templates import general_faq_partial

        response = (general_faq_partial | llm).invoke({"query": "Does LearnSphere accept PayPal?"})
        assert response.content
