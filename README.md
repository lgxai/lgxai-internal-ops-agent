# Internal AI Ops Agent — Job History Retrieval, Scope Drafting & Director Console

A two-tier internal AI assistant that lets ops teams query past jobs, procedures, and pricing in natural language — and lets directors issue corrections and refine business logic through a separate private interface.

## What it does

Ops-heavy teams have years of job history locked inside a CRM that nobody has time to search properly. When a staff member needs to scope a similar job, they ask a colleague or spend 20 minutes digging. This agent replaces that.

**Staff interface** (`/staff`): ask questions in plain language — "Show me all flat roof jobs in the last 12 months" or "Draft a scope for a gutter replacement at 45 King Street." The agent calls tools to search HubSpot job history, pull relevant past scopes, check the pricing guide, and generate a draft — all in one response.

**Director interface** (`/director`, password-protected): full access to pricing logic, correction controls, and business analysis. Corrections issued by the director persist for the session and propagate to the staff agent immediately.

Two design decisions worth noting:
1. **Tool use over RAG alone** — the agent doesn't just retrieve chunks, it understands which tool to call and why. Multi-tool chaining on a single query is the norm, not the exception.
2. **Honesty over hallucination** — if the data isn't there, the agent says so. It doesn't fabricate past jobs or invent prices.

## Stack

- Python, FastAPI
- Claude API (tool use) — `claude-opus-4-7`
- ChromaDB (semantic search over job history + knowledge base)
- HubSpot API (CRM data)
- Vanilla JS frontend (staff + director UIs)

## Setup

1. Clone the repo
2. Create a virtual environment: `python -m venv venv && source venv/Scripts/activate` (Windows) or `source venv/bin/activate` (Mac/Linux)
3. Install dependencies: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill in credentials
5. Seed HubSpot with mock job data: `python data/seed_hubspot.py`
6. Build the ChromaDB vector index: `python data/build_index.py`
7. Run: `uvicorn app.main:app --reload`
8. Staff UI: `http://localhost:8000/staff`
9. Director UI: `http://localhost:8000/director` (password from `.env`)

## Environment variables

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Your Claude API key |
| `HUBSPOT_ACCESS_TOKEN` | HubSpot private app token (needs `crm.objects.deals` read/write) |
| `DIRECTOR_PASSWORD` | Password for the director interface |

## Agent tools

| Tool | What it does |
|---|---|
| `list_all_jobs` | Returns all jobs in HubSpot (used for value/date range queries) |
| `search_job_history` | Semantic search over past jobs via ChromaDB |
| `get_job_details` | Fetch full details for a specific deal ID |
| `search_procedures` | Semantic search over the knowledge base markdown files |
| `draft_scope` | Retrieve similar past scopes + generate a new draft |

Directors also have access to `record_correction` — corrections are written to disk and injected into the staff agent's system prompt on the next request.

## Notes

Built as a portfolio piece. `seed_hubspot.py` creates 30 mock deals in your HubSpot dev account. All data is fictional.
