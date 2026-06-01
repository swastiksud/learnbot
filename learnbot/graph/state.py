from __future__ import annotations

from typing import Annotated, Optional

from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages
from typing_extensions import TypedDict


class LearnBotState(TypedDict):
    # add_messages causes node returns to *append* rather than replace.
    messages: Annotated[list[BaseMessage], add_messages]

    user_input: str
    intent: Optional[str]          # "course" | "support" | "faq" | None
    safety_status: str             # "pending" | "safe" | "unsafe" | "review_needed"
    safety_flags: list[dict]
    agent_response: Optional[str]
    tool_calls_made: list[str]
    processing_metadata: dict      # timestamps, agent_used, etc.


__all__ = ["LearnBotState"]
