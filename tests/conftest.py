"""Shared pytest fixtures."""

from __future__ import annotations

import pytest


@pytest.fixture(scope="session")
def llm():
    from learnbot.config import get_llm
    return get_llm()


def pytest_configure(config):
    config.addinivalue_line("markers", "unit: no external API calls")
    config.addinivalue_line("markers", "integration: requires GEMINI_API_KEY")
