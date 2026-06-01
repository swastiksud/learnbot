"""
Compiles and exports the LearnBot StateGraph.
"""

from __future__ import annotations

from pathlib import Path

from langgraph.graph import END, StateGraph

from learnbot.graph.nodes import (
    course_handler,
    faq_handler,
    intent_classifier,
    receive_input,
    rejection_handler,
    route_after_intent,
    route_after_safety,
    safety_check,
    support_handler,
)
from learnbot.graph.state import LearnBotState


def build_graph():
    builder = StateGraph(LearnBotState)

    builder.add_node("receive_input", receive_input)
    builder.add_node("safety_check", safety_check)
    builder.add_node("intent_classifier", intent_classifier)
    builder.add_node("course_handler", course_handler)
    builder.add_node("support_handler", support_handler)
    builder.add_node("faq_handler", faq_handler)
    builder.add_node("rejection_handler", rejection_handler)

    builder.set_entry_point("receive_input")
    builder.add_edge("receive_input", "safety_check")

    builder.add_conditional_edges(
        "safety_check",
        route_after_safety,
        {"intent_classifier": "intent_classifier", "rejection_handler": "rejection_handler"},
    )
    builder.add_conditional_edges(
        "intent_classifier",
        route_after_intent,
        {
            "course_handler": "course_handler",
            "support_handler": "support_handler",
            "faq_handler": "faq_handler",
        },
    )

    builder.add_edge("course_handler", END)
    builder.add_edge("support_handler", END)
    builder.add_edge("faq_handler", END)
    builder.add_edge("rejection_handler", END)

    return builder.compile()


learnbot_graph = build_graph()


def export_graph_diagram(output_path: str | Path = "learnbot_graph.png") -> Path:
    """Export the graph as PNG (falls back to .mmd if playwright is absent)."""
    output_path = Path(output_path)
    try:
        png_bytes: bytes = learnbot_graph.get_graph().draw_mermaid_png()
        output_path.write_bytes(png_bytes)
        print(f"Graph diagram saved to {output_path}")
        return output_path
    except Exception as err:
        mmd_path = output_path.with_suffix(".mmd")
        mmd_path.write_text(learnbot_graph.get_graph().draw_mermaid(), encoding="utf-8")
        print(f"PNG generation failed ({err}). Mermaid source saved to {mmd_path}")
        return mmd_path


__all__ = ["learnbot_graph", "build_graph", "export_graph_diagram"]
