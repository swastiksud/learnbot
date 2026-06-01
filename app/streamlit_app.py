"""
LearnBot Streamlit UI.
Run: streamlit run app/streamlit_app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Make the project root importable when running directly.
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from langchain_core.messages import HumanMessage

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="LearnBot — LearnSphere Assistant",
    page_icon="🎓",
    layout="wide",
)

# ── Session state ──────────────────────────────────────────────────────────────

if "history" not in st.session_state:
    st.session_state.history: list[dict] = []  # [{"role": "user"|"bot", "content": str}]
if "last_meta" not in st.session_state:
    st.session_state.last_meta: dict = {}


# ── Graph (cached so it compiles only once) ────────────────────────────────────

@st.cache_resource(show_spinner="Compiling LearnBot graph…")
def get_graph():
    from learnbot.graph.workflow import learnbot_graph
    return learnbot_graph


def invoke_graph(user_message: str) -> dict:
    graph = get_graph()
    return graph.invoke(
        {
            "messages": [HumanMessage(content=user_message)],
            "user_input": "",
            "intent": None,
            "safety_status": "pending",
            "safety_flags": [],
            "agent_response": None,
            "tool_calls_made": [],
            "processing_metadata": {},
        }
    )


# ── Sidebar ────────────────────────────────────────────────────────────────────

with st.sidebar:
    st.title("🎓 LearnBot")
    st.caption("Powered by LearnSphere · GPT-4o Mini · LangGraph")

    st.divider()
    st.subheader("About")
    st.markdown(
        """
LearnBot routes your question to the right specialist agent:

| Intent | Agent | Tools |
|--------|-------|-------|
| 📚 Course | Course Advisor | `get_course_info`, `check_enrollment` |
| 🛠 Support | Help-desk | `create_support_ticket`, `get_faq` |
| ❓ FAQ | FAQ Bot | `get_faq_answer` |

Safety checks run on every message before any LLM call.
        """
    )

    st.divider()
    st.subheader("Last turn")
    meta = st.session_state.last_meta
    if meta:
        intent = meta.get("intent") or "—"
        safety = meta.get("safety_status", "—")
        tools = meta.get("tool_calls_made") or []
        agent = meta.get("processing_metadata", {}).get("agent_used", "—")

        safety_color = {"safe": "🟢", "unsafe": "🔴", "review_needed": "🟡", "pending": "⚪"}.get(
            safety, "⚪"
        )

        st.markdown(f"**Intent:** `{intent}`")
        st.markdown(f"**Safety:** {safety_color} `{safety}`")
        st.markdown(f"**Agent:** `{agent}`")
        if tools:
            st.markdown(f"**Tools called:**")
            for t in tools:
                st.markdown(f"  - `{t}`")
        flags = meta.get("safety_flags", [])
        if flags:
            st.markdown("**Safety flags:**")
            for f in flags:
                st.markdown(f"  - `{f['category']}` ({f['severity']})")
    else:
        st.caption("No conversation yet.")

    st.divider()
    if st.button("🗑 Clear conversation"):
        st.session_state.history = []
        st.session_state.last_meta = {}
        st.rerun()

# ── Main chat area ─────────────────────────────────────────────────────────────

st.title("LearnSphere — Student Assistant")
st.caption("Ask about courses, get support, or look up FAQs.")

# Render chat history
for turn in st.session_state.history:
    with st.chat_message(turn["role"] if turn["role"] != "bot" else "assistant"):
        st.markdown(turn["content"])

# Chat input
if prompt := st.chat_input("Ask LearnBot anything…"):
    # Show user message immediately
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Run graph
    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                result = invoke_graph(prompt)
                response = result.get("agent_response") or "I couldn't generate a response."
            except Exception as exc:
                response = f"An error occurred: {exc}"
                result = {}

        st.markdown(response)

    st.session_state.history.append({"role": "bot", "content": response})
    st.session_state.last_meta = result
    st.rerun()
