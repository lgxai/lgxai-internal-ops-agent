"""Tool implementations for the ops agent."""
import os
import json
import time
from pathlib import Path
import requests
from .search import search_jobs, search_kb

HUBSPOT_TOKEN = os.environ.get("HUBSPOT_ACCESS_TOKEN", "")
HUBSPOT_BASE = "https://api.hubapi.com"
HUBSPOT_HEADERS = {"Authorization": f"Bearer {HUBSPOT_TOKEN}"}

CORRECTIONS_PATH = Path(__file__).parent.parent / "corrections.json"


def load_corrections() -> list[dict]:
    if not CORRECTIONS_PATH.exists():
        return []
    try:
        return json.loads(CORRECTIONS_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []


def save_correction(topic: str, value: str, note: str = "") -> dict:
    items = load_corrections()
    entry = {
        "topic": topic.strip(),
        "value": value.strip(),
        "note": note.strip(),
        "ts": int(time.time()),
    }
    items = [c for c in items if c.get("topic", "").lower() != entry["topic"].lower()]
    items.append(entry)
    CORRECTIONS_PATH.write_text(json.dumps(items, indent=2), encoding="utf-8")
    return entry


def format_corrections_for_prompt() -> str:
    items = load_corrections()
    if not items:
        return ""
    lines = ["", "ACTIVE DIRECTOR OVERRIDES (these supersede the knowledge base):"]
    for c in items:
        line = f"- {c['topic']}: {c['value']}"
        if c.get("note"):
            line += f" ({c['note']})"
        lines.append(line)
    lines.append(
        "When answering, prefer these overrides over anything in search_procedures results."
    )
    return "\n".join(lines)

TOOL_DEFINITIONS = [
    {
        "name": "list_all_jobs",
        "description": (
            "Retrieve all jobs from HubSpot with their names, amounts, stages, and close dates. "
            "Use this when asked to filter, sort, or analyse jobs by value (e.g. 'jobs over £5,000'), "
            "by stage (won, lost, in progress), by date range, or when asked for pipeline analysis, "
            "conversion rates, or any question requiring a full list rather than a keyword search."
        ),
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "search_job_history",
        "description": (
            "Search past jobs and deals by keyword, job type, address, or description. "
            "Returns a list of matching jobs with summaries and deal IDs. "
            "Use this first when asked about past work, similar jobs, or job history."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Natural language search query, e.g. 'flat roof EPDM commercial Manchester'",
                }
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_job_details",
        "description": (
            "Get full details of a specific job by HubSpot deal ID. "
            "Returns deal name, amount, stage, close date, and all notes. "
            "Use this after search_job_history to get the full record of a specific job."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "deal_id": {
                    "type": "string",
                    "description": "HubSpot deal ID from search_job_history results",
                }
            },
            "required": ["deal_id"],
        },
    },
    {
        "name": "search_procedures",
        "description": (
            "Search the company knowledge base for procedures, pricing, scope templates, "
            "exclusions, and materials information. "
            "Use this when asked about rates, how to handle a job type, standard exclusions, "
            "or what materials to use."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Natural language query, e.g. 'flat roof pricing per sqm' or 'insurance job procedure'",
                }
            },
            "required": ["query"],
        },
    },
    {
        "name": "record_correction",
        "description": (
            "DIRECTOR-ONLY. Record a correction or new business rule (e.g. updated pricing, "
            "revised procedure, new exclusion). You MUST call this whenever the director gives "
            "you a correction, before acknowledging it in your reply. The correction is "
            "persisted and applied to all subsequent staff and director queries."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": "Short topic key, e.g. 'flat roof EPDM rate', 'gutter replacement minimum charge'",
                },
                "value": {
                    "type": "string",
                    "description": "The new value or rule, e.g. '£85/sqm', 'minimum £350 callout'",
                },
                "note": {
                    "type": "string",
                    "description": "Optional context, e.g. 'effective immediately', 'commercial only'",
                },
            },
            "required": ["topic", "value"],
        },
    },
    {
        "name": "draft_scope",
        "description": (
            "Draft a scope of works for a new job. Searches for similar past jobs and "
            "matching scope templates, then generates a draft scope. "
            "Use when asked to draft, write, or create a scope of works."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "job_type": {
                    "type": "string",
                    "description": "Type of job, e.g. 'flat roof replacement', 'gutter replacement', 'repointing'",
                },
                "address": {
                    "type": "string",
                    "description": "Property address for the job",
                },
                "notes": {
                    "type": "string",
                    "description": "Any additional notes or client requirements",
                },
            },
            "required": ["job_type", "address"],
        },
    },
]


def run_tool(name: str, inputs: dict) -> str:
    if name == "list_all_jobs":
        return _list_all_jobs()
    if name == "search_job_history":
        return _search_job_history(inputs["query"])
    if name == "get_job_details":
        return _get_job_details(inputs["deal_id"])
    if name == "search_procedures":
        return _search_procedures(inputs["query"])
    if name == "record_correction":
        entry = save_correction(inputs["topic"], inputs["value"], inputs.get("note", ""))
        return (
            f"Correction recorded and now active for all users.\n"
            f"Topic: {entry['topic']}\nValue: {entry['value']}"
            + (f"\nNote: {entry['note']}" if entry["note"] else "")
        )
    if name == "draft_scope":
        return _draft_scope(inputs["job_type"], inputs["address"], inputs.get("notes", ""))
    return f"Unknown tool: {name}"


def _list_all_jobs() -> str:
    all_deals = []
    after = None
    while True:
        url = (
            f"{HUBSPOT_BASE}/crm/v3/objects/deals"
            "?properties=dealname,amount,dealstage,closedate&limit=100"
        )
        if after:
            url += f"&after={after}"
        r = requests.get(url, headers=HUBSPOT_HEADERS)
        if not r.ok:
            return f"Could not retrieve deals: {r.status_code}"
        data = r.json()
        all_deals.extend(data.get("results", []))
        after = data.get("paging", {}).get("next", {}).get("after")
        if not after:
            break

    if not all_deals:
        return "No deals found in HubSpot."

    stage_map = {
        "5250308320": "Lead",
        "5250308321": "Qualified",
        "5250308322": "Contract Sent",
        "5250308323": "Won",
        "5250308324": "Invoice Sent",
        "5250308325": "Payment Collected",
        "5250308326": "Lost",
    }

    lines = [f"All jobs ({len(all_deals)} total):\n"]
    for d in all_deals:
        p = d["properties"]
        amount = float(p.get("amount") or 0)
        stage = stage_map.get(p.get("dealstage", ""), p.get("dealstage", "Unknown"))
        close = (p.get("closedate") or "")[:10]
        lines.append(
            f"- {p.get('dealname','(no name)')} | £{amount:,.0f} | {stage} | {close} | ID: {d['id']}"
        )
    return "\n".join(lines)


def _search_job_history(query: str) -> str:
    results = search_jobs(query, top_k=5)
    if not results:
        return "No matching jobs found."
    lines = [f"Found {len(results)} matching jobs:\n"]
    for r in results:
        lines.append(
            f"- **{r['deal_name']}** (Deal ID: {r['deal_id']}, relevance: {r['relevance_score']})\n"
            f"  {r['snippet'][:200]}...\n"
        )
    return "\n".join(lines)


def _get_job_details(deal_id: str) -> str:
    r = requests.get(
        f"{HUBSPOT_BASE}/crm/v3/objects/deals/{deal_id}"
        "?properties=dealname,amount,dealstage,closedate,description",
        headers=HUBSPOT_HEADERS,
    )
    if not r.ok:
        return f"Could not retrieve deal {deal_id}: {r.status_code}"
    props = r.json()["properties"]
    return (
        f"**Deal:** {props.get('dealname', 'N/A')}\n"
        f"**Amount:** £{props.get('amount', '0')}\n"
        f"**Stage:** {props.get('dealstage', 'N/A')}\n"
        f"**Close Date:** {props.get('closedate', 'N/A')}\n\n"
        f"**Full Notes:**\n{props.get('description', 'No notes available.')}"
    )


def _search_procedures(query: str) -> str:
    results = search_kb(query, top_k=4)
    if not results:
        return "No relevant procedures or pricing found."
    lines = [f"Found {len(results)} relevant sections:\n"]
    for r in results:
        lines.append(f"**[{r['source']}]** (relevance: {r['relevance_score']})\n{r['text']}\n")
    return "\n".join(lines)


def _draft_scope(job_type: str, address: str, notes: str) -> str:
    similar = search_jobs(f"{job_type} {notes}", top_k=3)
    templates = search_kb(f"scope template {job_type}", top_k=2)
    pricing = search_kb(f"{job_type} pricing rate", top_k=1)

    context_parts = [f"Job type: {job_type}\nAddress: {address}\nNotes: {notes}\n"]

    if similar:
        context_parts.append("Similar past jobs:")
        for s in similar:
            context_parts.append(f"- {s['deal_name']}: {s['snippet'][:300]}")

    if templates:
        context_parts.append("\nRelevant scope templates:")
        for t in templates:
            context_parts.append(t["text"])

    if pricing:
        context_parts.append("\nPricing reference:")
        context_parts.append(pricing[0]["text"])

    return "DRAFT_SCOPE_CONTEXT:\n" + "\n".join(context_parts)
