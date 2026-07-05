# Pathfinder AI

A multi-agent **career guidance** system built with Google's Agent Development
Kit (ADK). Give it your background and a target role, and a team of specialized
agents will assess your skills, build a learning roadmap, find funding, plan a
portfolio, and prepare you for interviews — then synthesize everything into one
plan.

It uses ADK `Agent` definitions, `SequentialAgent`/`ParallelAgent`
orchestration, and a save-output-to-state callback so agents hand work to each
other through shared session state.

## Core Features

- **End-to-End Orchestration**: Seamlessly transitions from profile discovery to interview prep.
- **Evidence-Based Assessment**: Uses optional GitHub integration to validate technical skills.
- **Distributed Tools**: Leverages the Model Context Protocol (MCP) for out-of-process tool execution.
- **Graceful Degradation**: External API dependencies (YouTube, Search) are optional and fail silently with best-effort advice.
- **Privacy First**: Integrated PII filtering and explicit consent management for sensitive data.

## Architecture

```
pathfinder-ai/
├── agents/
│   ├── orchestrator.py       # SequentialAgent + ParallelAgent pipeline + synthesizer
│   ├── discovery_agent.py    # → user_profile
│   ├── skills_agent.py       # → skill_assessment   (career_skill, github_skill)
│   ├── roadmap_agent.py      # → roadmap
│   ├── scholarship_agent.py  # → scholarships
│   ├── portfolio_agent.py    # → portfolio_plan     (github_skill)
│   └── interview_agent.py    # → interview_prep     (interview_skill)
├── skills/                   # Plain-function tools, passed to agents as ADK FunctionTools
│   ├── career_skill.py       # role requirements, skill-gap comparison
│   ├── github_skill.py       # GitHub profile analysis, portfolio ideas
│   └── interview_skill.py    # question generation + answer rubric
├── mcp/                      # Optional MCP servers (distributed tool sources)
│   ├── github_server.py
│   ├── youtube_server.py
│   └── search_server.py
├── security/
│   ├── pii_filter.py         # regex PII detection/redaction for safe logging
│   └── consent_manager.py    # gates privacy-sensitive actions (e.g. GitHub)
├── ui/
│   └── app.py                # FastAPI app; runs the pipeline in-process & streams progress
├── docs/
│   └── architecture.md       # diagram source (export to architecture.png)
└── README.md
```

The full data-flow diagram lives in [docs/architecture.md](docs/architecture.md).

## How it works

1. **Discovery** turns your free-form message into a structured profile.
2. **Skills** compares your skills to the target role and finds the gaps
   (optionally using your public GitHub activity as evidence).
3. **Roadmap** designs a phased, time-boxed learning plan.
4. In parallel: **Scholarship** finds funding, **Portfolio** designs projects,
   and **Interview** builds a prep plan.
5. **Synthesizer** combines it all into one Markdown career plan.

Each agent saves its output to session state; the next agent reads it via `{key}`
templating in its instructions.

## Requirements

* Python 3.10–3.13
* [uv](https://docs.astral.sh/uv/) (recommended) or pip
* A Gemini API key **or** Google Cloud / Vertex AI credentials

## Quick start

```bash
cd pathfinder-ai
cp .env.example .env          # then fill in GOOGLE_API_KEY (or Vertex settings)
uv sync                       # or: pip install -r requirements.txt
```

Run the web app:

```bash
# macOS/Linux
./run_local.sh

# Windows (PowerShell)
./run_local.ps1

# or directly
uv run python ui/app.py
```

Open **http://localhost:8000** and describe your goal, e.g.
*"I'm a junior dev who knows Python & SQL and wants to become an ML engineer."*

## Configuration

All set via environment variables (see `.env.example`):

| Variable | Purpose |
|---|---|
| `GOOGLE_API_KEY` | Gemini API key (when not using Vertex) |
| `GOOGLE_GENAI_USE_VERTEXAI` / `GOOGLE_CLOUD_PROJECT` / `GOOGLE_CLOUD_LOCATION` | Use Vertex AI instead |
| `PATHFINDER_MODEL` / `PATHFINDER_REASONING_MODEL` | Model overrides |
| `GITHUB_TOKEN` | Raises GitHub API rate limits (optional) |
| `YOUTUBE_API_KEY`, `SEARCH_API_KEY`, `SEARCH_ENGINE_ID` | Enable live MCP server results (optional) |

Every external integration **degrades gracefully** — without keys, the tools
return clear best-effort guidance instead of failing.

## Privacy & safety

* **`security/pii_filter.py`** scrubs emails, phone numbers, SSNs, credit-card
  numbers and IPs from text before it is logged.
* **`security/consent_manager.py`** gates privacy-sensitive actions. GitHub
  analysis only runs if the user opts in (the checkbox in the UI, or the
  `consents` field on `/api/chat_stream`).

## The MCP servers

`mcp/` contains standalone Model Context Protocol servers that expose the same
skills as distributed tools, so they can run out-of-process. Run one with:

```bash
python mcp/github_server.py     # stdio transport
```

Point any MCP client (including ADK's `MCPToolset`) at it to use the tools
out-of-process. By default the agents call the in-process `skills/` functions so
the app runs as a single service with no extra setup.
