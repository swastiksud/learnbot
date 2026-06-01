"""LearnBot CLI demo — runs four sample queries through the compiled graph."""

from __future__ import annotations

from langchain_core.messages import HumanMessage

from learnbot.graph.workflow import export_graph_diagram, learnbot_graph


def run_query(user_message: str) -> None:
    print(f"\n{'=' * 60}")
    print(f"USER : {user_message}")
    print("=" * 60)

    result = learnbot_graph.invoke(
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

    print(f"INTENT   : {result['intent']}")
    print(f"SAFETY   : {result['safety_status']}")
    print(f"TOOLS    : {result['tool_calls_made']}")
    print(f"RESPONSE :\n{result['agent_response']}")
    print(f"TIME     : {result['processing_metadata'].get('completion_timestamp', 'n/a')}")


_DEMO_QUERIES = [
    "What are the prerequisites for the Machine Learning course ML301?",
    "I'm getting a 403 error when trying to access my purchased WD401 course videos.",
    "How do I download my certificate?",
    "Write my essay on neural networks for my assignment.",
]


def main() -> None:
    export_graph_diagram("learnbot_graph.png")
    for query in _DEMO_QUERIES:
        run_query(query)


if __name__ == "__main__":
    main()
