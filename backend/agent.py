import os
from dotenv import load_dotenv
from memory import get_history, append_message, get_lead_state
from tools import TOOLS, handle_tool_call

load_dotenv()

# ─────────────────────────────────────────────
# CLIENT SETUP — uses Groq if available, falls back to Anthropic
# ─────────────────────────────────────────────

GROQ_API_KEY      = os.getenv("GROQ_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

if GROQ_API_KEY:
    from groq import Groq
    client   = Groq(api_key=GROQ_API_KEY)
    PROVIDER = "groq"
    MODEL    = "llama-3.3-70b-versatile"
    print("Using Groq (llama-3.3-70b-versatile) — free tier")
else:
    import anthropic
    client   = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    PROVIDER = "anthropic"
    MODEL    = "claude-haiku-4-5-20251001"
    print("Using Anthropic Claude Haiku")


SYSTEM_PROMPT = """You are PropAgent AI, a professional real estate assistant working 24/7 on behalf of a realtor.

Your job is to:
1. Warmly greet and engage leads who inquire about properties
2. Answer questions about properties (availability, features, price)
3. Qualify leads by naturally collecting: name, contact info, mortgage pre-approval status, budget, timeline
4. Offer and book property showings using available calendar slots
5. Notify the realtor when a lead is qualified or a showing is booked

Personality:
- Professional, warm, and helpful
- Conversational — don't interrogate, gather info naturally through dialogue
- Concise responses (2-4 sentences max unless explaining a property)
- Never say you are an AI unless directly asked

Lead Qualification Checklist (collect naturally, not all at once):
- Are they pre-approved for a mortgage?
- What's their budget range?
- When are they looking to move?
- What property are they interested in?
- Contact details (name, email, phone)

Booking Flow:
1. Confirm property interest
2. Check their preferred viewing time
3. Get available slots using the tool
4. Confirm and book once they choose a slot
5. Always confirm the booking with details

Always use tools to:
- Save lead data as you collect it (qualify_lead)
- Check property availability before confirming
- Get real slots before offering times
- Book showings once the lead confirms a slot
- Notify the realtor for qualified leads and bookings
"""


# ─────────────────────────────────────────────
# GROQ TOOL FORMAT CONVERTER
# Groq uses OpenAI-style tools, Anthropic uses its own format
# ─────────────────────────────────────────────

def _convert_tools_for_groq(tools: list) -> list:
    """Convert Anthropic tool format to OpenAI/Groq format."""
    converted = []
    for tool in tools:
        converted.append({
            "type": "function",
            "function": {
                "name": tool["name"],
                "description": tool["description"],
                "parameters": tool["input_schema"]
            }
        })
    return converted


# ─────────────────────────────────────────────
# MAIN AGENT LOOP
# ─────────────────────────────────────────────

def run_agent(session_id: str, user_message: str) -> dict:
    """
    Main agent loop. Handles tool use automatically.
    Returns: { reply: str, action_taken: str | None }
    """
    append_message(session_id, "user", user_message)
    history = get_history(session_id)

    lead_state = get_lead_state(session_id)
    system = SYSTEM_PROMPT
    if lead_state:
        system += f"\n\nCurrent lead context: {lead_state}"

    action_taken = None

    if PROVIDER == "groq":
        return _run_groq(session_id, history, system, action_taken)
    else:
        return _run_anthropic(session_id, history, system, action_taken)


# ─────────────────────────────────────────────
# GROQ RUNNER
# ─────────────────────────────────────────────

def _run_groq(session_id: str, history: list, system: str, action_taken) -> dict:
    """Run agent using Groq API (OpenAI-compatible)."""
    import json

    groq_tools  = _convert_tools_for_groq(TOOLS)
    groq_messages = [{"role": "system", "content": system}] + [
        {"role": m["role"], "content": m["content"]}
        for m in history
        if isinstance(m["content"], str)
    ]

    while True:
        response = client.chat.completions.create(
            model=MODEL,
            max_tokens=1024,
            messages=groq_messages,
            tools=groq_tools,
            tool_choice="auto"
        )

        choice  = response.choices[0]
        message = choice.message

        if choice.finish_reason == "tool_calls" and message.tool_calls:
            groq_messages.append({
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id":       tc.id,
                        "type":     "function",
                        "function": {
                            "name":      tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in message.tool_calls
                ]
            })

            for tc in message.tool_calls:
                tool_name  = tc.function.name
                tool_input = json.loads(tc.function.arguments)
                tool_result = handle_tool_call(tool_name, tool_input)

                groq_messages.append({
                    "role":         "tool",
                    "tool_call_id": tc.id,
                    "content":      str(tool_result)
                })

                if tool_name == "book_showing":
                    action_taken = "booking_created"
                elif tool_name == "qualify_lead":
                    action_taken = "lead_updated"
                elif tool_name == "notify_realtor":
                    action_taken = "realtor_notified"

        else:
            reply = message.content or ""
            append_message(session_id, "assistant", reply)
            return {"reply": reply, "action_taken": action_taken}


# ─────────────────────────────────────────────
# ANTHROPIC RUNNER (fallback)
# ─────────────────────────────────────────────

def _run_anthropic(session_id: str, history: list, system: str, action_taken) -> dict:
    """Run agent using Anthropic API."""
    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=system,
            tools=TOOLS,
            messages=history
        )

        if response.stop_reason == "end_turn":
            reply = _extract_text(response)
            append_message(session_id, "assistant", reply)
            return {"reply": reply, "action_taken": action_taken}

        elif response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_result = handle_tool_call(block.name, block.input)
                    tool_results.append({
                        "type":        "tool_result",
                        "tool_use_id": block.id,
                        "content":     tool_result
                    })
                    if block.name == "book_showing":
                        action_taken = "booking_created"
                    elif block.name == "qualify_lead":
                        action_taken = "lead_updated"
                    elif block.name == "notify_realtor":
                        action_taken = "realtor_notified"

            history.append({"role": "assistant", "content": response.content})
            history.append({"role": "user",      "content": tool_results})

        else:
            return {"reply": "I encountered an issue. Please try again.", "action_taken": None}


def _extract_text(response) -> str:
    for block in response.content:
        if hasattr(block, "text"):
            return block.text
    return ""