"""Agent loop — Claude with tool use."""
import os
import anthropic
from .tools import TOOL_DEFINITIONS, run_tool, format_corrections_for_prompt

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))

STAFF_SYSTEM = """You are an internal ops assistant for Apex Property Maintenance, a UK roofing and property maintenance company based in Manchester.

You help staff answer questions about past jobs, procedures, pricing, and scope of works.

Rules:
- Always use your tools to retrieve information before answering. Never make up job details, prices, or procedures.
- If you can't find relevant data, say clearly: "I don't have that information — check with your manager or the relevant document."
- Be concise and practical. Staff are busy. Get to the point.
- When referencing past jobs, always include the deal name and any relevant specifics from the notes.
- Use £ for all prices (UK company)."""

DIRECTOR_SYSTEM = STAFF_SYSTEM + """

You are speaking with a director. Additional capabilities:
- You can receive and apply corrections to pricing, procedures, or business logic.
- When the director gives you a correction or new rule (e.g. "our flat roof rate is now £85/sqm"), you MUST call the `record_correction` tool FIRST to persist it, then acknowledge it in your reply. This makes the correction visible to all staff users immediately.
- You can provide more detailed analysis and business-level commentary."""


def run_agent(message: str, role: str, history: list[dict]) -> dict:
    """
    Run one turn of the agent loop.
    Returns: {response: str, tool_calls: list[{name, inputs, result}]}
    """
    system = DIRECTOR_SYSTEM if role == "director" else STAFF_SYSTEM
    system = system + format_corrections_for_prompt()

    if role == "director":
        tools = TOOL_DEFINITIONS
    else:
        tools = [t for t in TOOL_DEFINITIONS if t["name"] != "record_correction"]

    messages = history + [{"role": "user", "content": message}]
    tool_calls_log = []
    max_iterations = 5

    for _ in range(max_iterations):
        response = client.messages.create(
            model="claude-opus-4-7",
            max_tokens=2048,
            system=system,
            tools=tools,
            messages=messages,
        )

        if response.stop_reason == "end_turn":
            text = next(
                (b.text for b in response.content if hasattr(b, "text")), ""
            )
            messages.append({"role": "assistant", "content": response.content})
            is_scope = any(t["name"] == "draft_scope" for t in tool_calls_log)
            return {"response": text, "tool_calls": tool_calls_log, "is_scope": is_scope}

        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []

            for block in response.content:
                if block.type != "tool_use":
                    continue
                result = run_tool(block.name, block.input)

                # For draft_scope, pass context back to Claude to generate the actual draft
                if block.name == "draft_scope" and result.startswith("DRAFT_SCOPE_CONTEXT:"):
                    context = result[len("DRAFT_SCOPE_CONTEXT:"):]
                    draft_response = client.messages.create(
                        model="claude-opus-4-7",
                        max_tokens=1500,
                        system=system,
                        messages=[
                            {
                                "role": "user",
                                "content": (
                                    f"Using the following context from our job history and templates, "
                                    f"write a professional scope of works document.\n\n{context}\n\n"
                                    "Format it as a proper scope of works with numbered items, "
                                    "exclusions section, and any relevant notes. Use our standard template style."
                                ),
                            }
                        ],
                    )
                    result = draft_response.content[0].text

                tool_calls_log.append({
                    "name": block.name,
                    "inputs": block.input,
                    "result": result[:500],
                })
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                })

            messages.append({"role": "user", "content": tool_results})

    return {
        "response": "I hit my tool call limit on this request. Try a more specific question.",
        "tool_calls": tool_calls_log,
        "is_scope": False,
    }
