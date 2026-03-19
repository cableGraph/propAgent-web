import httpx
import os
from datetime import datetime, timedelta
from memory import update_lead_state, get_lead_state

# ─────────────────────────────────────────────
# TOOL DEFINITIONS (passed to Claude API)
# ─────────────────────────────────────────────

TOOLS = [
    {
        "name": "qualify_lead",
        "description": "Save lead qualification data collected from the conversation. Call this when you learn any detail about the lead.",
        "input_schema": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string"},
                "name": {"type": "string", "description": "Lead's full name"},
                "email": {"type": "string"},
                "phone": {"type": "string"},
                "interested_property": {"type": "string", "description": "Address or description of property they're interested in"},
                "pre_approved": {"type": "string", "description": "Whether they are mortgage pre-approved — yes, no, or unknown"},
                "budget": {"type": "string", "description": "Their budget range"},
                "timeline": {"type": "string", "description": "When they want to move"}
            },
            "required": ["session_id"]
        }
    },
    {
        "name": "check_property_availability",
        "description": "Check if a property is available for viewing",
        "input_schema": {
            "type": "object",
            "properties": {
                "property_address": {"type": "string"}
            },
            "required": ["property_address"]
        }
    },
    {
        "name": "get_available_slots",
        "description": "Get available appointment slots for property viewings in the next 7 days",
        "input_schema": {
            "type": "object",
            "properties": {
                "preferred_date": {"type": "string", "description": "Preferred date e.g. 'Thursday', '2026-03-20'"}
            }
        }
    },
    {
        "name": "book_showing",
        "description": "Book a property showing/viewing appointment",
        "input_schema": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string"},
                "property_address": {"type": "string"},
                "datetime_slot": {"type": "string", "description": "The chosen slot e.g. 'Thursday 2:00 PM'"},
                "lead_name": {"type": "string"},
                "lead_email": {"type": "string"},
                "lead_phone": {"type": "string"}
            },
            "required": ["session_id", "property_address", "datetime_slot"]
        }
    },
    {
        "name": "notify_realtor",
        "description": "Send a notification to the realtor about a qualified lead or booking",
        "input_schema": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string"},
                "event_type": {"type": "string", "description": "e.g. 'lead_qualified', 'showing_booked', 'hot_lead'"},
                "summary": {"type": "string", "description": "Brief summary of what happened"}
            },
            "required": ["session_id", "event_type", "summary"]
        }
    }
]


# ─────────────────────────────────────────────
# TOOL HANDLERS
# ─────────────────────────────────────────────

def handle_tool_call(tool_name: str, tool_input: dict) -> str:
    if tool_name == "qualify_lead":
        return tool_qualify_lead(tool_input)
    elif tool_name == "check_property_availability":
        return tool_check_property(tool_input)
    elif tool_name == "get_available_slots":
        return tool_get_slots(tool_input)
    elif tool_name == "book_showing":
        return tool_book_showing(tool_input)
    elif tool_name == "notify_realtor":
        return tool_notify_realtor(tool_input)
    return "Tool not found"


def tool_qualify_lead(data: dict) -> str:
    session_id = data.pop("session_id")
    update_lead_state(session_id, data)
    return f"Lead data saved: {data}"


def tool_check_property(data: dict) -> str:
    # In production: query your property DB or MLS API
    address = data["property_address"]
    # Simulated response - replace with real DB query
    return f"Property at {address} is available for viewing."


def tool_get_slots(data: dict) -> str:
    # In production: query Google Calendar / Calendly API
    preferred = data.get("preferred_date", "this week")
    # Simulated slots - replace with real calendar integration
    slots = [
        "Thursday March 20 at 10:00 AM",
        "Thursday March 20 at 2:00 PM",
        "Thursday March 20 at 4:30 PM",
        "Friday March 21 at 11:00 AM",
        "Friday March 21 at 3:00 PM"
    ]
    return f"Available slots for {preferred}: {', '.join(slots)}"


def tool_book_showing(data: dict) -> str:
    session_id = data["session_id"]
    # In production: create Google Calendar event + send confirmation email
    update_lead_state(session_id, {
        "status": "booked",
        "booked_slot": data.get("datetime_slot")
    })
    # Trigger n8n confirmation workflow
    _trigger_n8n_webhook("showing_booked", session_id, data)
    return f"Showing booked for {data.get('datetime_slot')} at {data.get('property_address')}. Confirmation sent."


def tool_notify_realtor(data: dict) -> str:
    session_id = data["session_id"]
    # Trigger n8n to send email/SMS/Slack to realtor
    _trigger_n8n_webhook(data["event_type"], session_id, data)
    return f"Realtor notified: {data['summary']}"


def _trigger_n8n_webhook(event_type: str, session_id: str, payload: dict):
    """Fire-and-forget webhook to n8n for downstream automations."""
    N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "http://localhost:5678/webhook/propagent")
    try:
        httpx.post(N8N_WEBHOOK_URL, json={
            "event_type": event_type,
            "session_id": session_id,
            "payload": payload
        }, timeout=5)
    except Exception as e:
        print(f"n8n webhook failed: {e}")