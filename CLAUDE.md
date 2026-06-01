# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Create and activate venv
python3 -m venv .venv && source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run unit tests (no API calls, no DB required)
.venv/bin/python -m pytest tests/ -m unit -v

# Run integration tests (requires GEMINI_API_KEY + running Postgres)
.venv/bin/python -m pytest tests/ -m integration -v

# Run a single test file
.venv/bin/python -m pytest tests/test_safety.py -v

# Run a single test by name
.venv/bin/python -m pytest tests/test_graph.py::TestRoutingFunctions::test_safe_routes_to_intent_classifier -v

# Start Streamlit UI locally
.venv/bin/streamlit run app/streamlit_app.py

# Run CLI demo (requires GEMINI_API_KEY)
.venv/bin/python main.py

# Start full stack (Postgres + Streamlit) via Docker
docker-compose -f infra/docker-compose.yml up --build

# Start only Postgres (for local dev with venv)
docker-compose -f infra/docker-compose.yml up postgres

# Export the graph diagram (PNG or .mmd fallback)
.venv/bin/python -c "from learnbot.graph.workflow import export_graph_diagram; export_graph_diagram()"
```

## Architecture

LearnBot is a stateful LangGraph chatbot for the fictional "LearnSphere" online learning platform.

### Package layout

```
learnbot/
  config.py          GEMINI_API_KEY, DATABASE_URL, get_llm()
  db/
    connection.py    psycopg2 pool, get_cursor() context manager
    queries.py       All data access — Postgres when DATABASE_URL is set,
                     bundled mock data otherwise (unit tests need no DB)
    _mock_data.py    In-memory catalogue that mirrors docker/init.sql exactly
  prompts/
    templates.py     Three ChatPromptTemplates + partial variants
  safety/
    detector.py      education_injection_detector, output_content_filter,
                     safe_learnsphere_invoke
  tools/
    lms.py           Four @tool functions — get_course_info,
                     check_enrollment_status, create_support_ticket,
                     get_faq_answer
  agents/
    scoped.py        Three lazy-singleton ReAct agents (course / support / faq)
  graph/
    state.py         LearnBotState TypedDict (8 fields, add_messages reducer)
    nodes.py         7 node functions + 2 conditional-edge routers
    workflow.py      build_graph(), learnbot_graph singleton, export_graph_diagram()
app/
  streamlit_app.py   Chat UI — sidebar shows intent/safety/tools per turn
infra/
  docker-compose.yml postgres + learnbot services
  Dockerfile
  db/
    init.sql         Postgres schema + seed data (6 courses, enrollments, FAQ)
```

### Request flow

```
User message
  → graph/workflow  (StateGraph)
      receive_input      extract HumanMessage → user_input
      safety_check       calls safety/detector → safety_status
      [edge 1]
          safe           → intent_classifier  (regex, no LLM)
          unsafe         → rejection_handler  → END
      [edge 2]
          course         → course_handler     (agents/scoped: course_agent)
          support        → support_handler    (agents/scoped: support_agent)
          faq            → faq_handler        (agents/scoped: faq_agent)
```

### DB fallback strategy

`db/queries.py` checks `bool(DATABASE_URL)` on every call:
- **Set** → queries hit Postgres via psycopg2 pool.
- **Not set** → reads from `db/_mock_data.py` (same data, no infrastructure).

This means `pytest -m unit` works with zero infrastructure. Integration tests
and Docker run against real Postgres with seed data from `docker/init.sql`.

### Key non-obvious decisions

- `messages` uses `Annotated[list, add_messages]` so node returns *append* rather than replace.
- Agents are `@lru_cache` lazy singletons — avoids requiring `GEMINI_API_KEY` at import time.
- `_build_agent()` in `agents/scoped.py` uses `inspect.signature` to handle both `state_modifier` (older LangGraph) and `prompt` (newer) parameter names.
- Tool-call extraction reads `AIMessage.tool_calls` (list of dicts with `"name"` key), not `ToolMessage`.
- Intent classification is pure regex — no LLM call, instant execution.

### Test markers

- `@pytest.mark.unit` — regex/logic + mock data only, no API calls, < 5 s total
- `@pytest.mark.integration` — live Gemini API + Postgres, each test may take 5–15 s

### Environment

```
# .env (project root)
GEMINI_API_KEY=...
TAVILY_API_KEY=...          # used sparingly; not a paid key

# Set automatically by docker-compose; set manually for local Postgres
DATABASE_URL=postgresql://learnsphere:learnsphere@localhost:5432/learnsphere
```
