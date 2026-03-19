"""
handoff.py
Detects when the AI agent should hand off to a human realtor.
Handles: escalation detection, notification, takeover, and resumption.
"""

import os
import re
import httpx
from enum import Enum
from datetime import datetime
from memory import get_lead_state, update_lead_state, get_history
from dotenv import load_dotenv

load_dotenv()


class HandoffReason(str, Enum):
    USER_REQUESTED = "user_requested"
    COMPLAINT      = "complaint"
    LEGAL_QUESTION = "legal_question"
    NEGOTIATION    = "negotiation"
    HIGH_VALUE     = "high_value"
    CONFUSION_LOOP = "confusion_loop"
    FRUSTRATED     = "frustrated"


# Keywords that trigger a handoff
HANDOFF_TRIGGERS = {
    HandoffReason.USER_REQUESTED: [
        r"\bhuman\b", r"\breal person\b", r"\bspeak to someone\b",
        r"\btalk to agent\b", r"\breal agent\b", r"\bnot a bot\b",
        r"\bno ai\b", r"\bno bot\b"
    ],
    HandoffReason.COMPLAINT: [
        r"\bthis is ridiculous\b", r"\bunacceptable\b", r"\bterrible service\b",
        r"\bscam\b", r"\bfraud\b"
    ],
    HandoffReason.LEGAL_QUESTION: [
        r"\blegal\b", r"\blawyer\b", r"\bcontract\b", r"\bdisclosure\b",
        r"\bzoning\b", r"\btitle issue\b", r"\blitigation\b"
    ],
    HandoffReason.NEGOTIATION: [
        r"\bmake an offer\b", r"\bcounter offer\b", r"\bnegotiate\b",
        r"\bbid\b", r"\bprice negotiat\b"
    ],
    HandoffReason.FRUSTRATED: [
        r"\bnot helping\b", r"\buseless\b", r"\bwaste of time\b",
        r"\bjust answer\b"
    ]
}


# ─────────────────────────────────────────────
# DETECTION
# ─────────────────────────────────────────────

def check_handoff_needed(session_id: str, user_message: str):
    """
    Returns (should_handoff: bool, reason: HandoffReason | None)
    Call this before running the agent on each message.
    """
    msg_lower = user_message.lower()

    # Pattern matching
    for reason, patterns in HANDOFF_TRIGGERS.items():
        for pattern in patterns:
            if re.search(pattern, msg_lower):
                return True, reason

    # Confusion loop: if recent messages are all very short
    history = get_history(session_id)
    if len(history) >= 8:
        recent_user_msgs = [
            m["content"] for m in history[-6:] if m["role"] == "user"
        ]
        if len(recent_user_msgs) >= 3:
            avg_len = sum(len(m) for m in recent_user_msgs) / len(recent_user_msgs)
            if avg_len < 25:
                return True, HandoffReason.CONFUSION_LOOP

    # High-value lead
    lead_state = get_lead_state(session_id)
    budget = str(lead_state.get("budget", ""))
    if any(x in budget for x in ["1M", "2M", "million", "1,000,000"]):
        return True, HandoffReason.HIGH_VALUE

    return False, None


def is_in_handoff_mode(session_id: str) -> bool:
    """Check if this session is currently handed off to a human."""
    state = get_lead_state(session_id)
    return state.get("handoff_active", False)


def activate_handoff(session_id: str, reason: HandoffReason) -> str:
    """
    Mark session as handed off, notify realtor, return message for lead.
    """
    update_lead_state(session_id, {
        "handoff_active": True,
        "handoff_reason": reason.value,
        "handoff_at": datetime.utcnow().isoformat()
    })

    _notify_realtor_handoff(session_id, reason)

    messages = {
        HandoffReason.USER_REQUESTED: "Of course! Connecting you with one of our agents now. They'll be with you shortly. 🤝",
        HandoffReason.COMPLAINT:      "I'm sorry for the experience. I'm connecting you with a senior agent immediately.",
        HandoffReason.LEGAL_QUESTION: "Great question — let me connect you with our specialist for a proper answer.",
        HandoffReason.NEGOTIATION:    "Excellent — let me bring in our agent to discuss the offer directly.",
        HandoffReason.HIGH_VALUE:     "Thank you for your interest. I'm connecting you with our senior advisor now.",
        HandoffReason.CONFUSION_LOOP: "Let me get one of our agents to assist you more directly.",
        HandoffReason.FRUSTRATED:     "I apologize. I'm escalating you to a human agent right away."
    }
    return messages.get(reason, "Connecting you with a human agent now...")


def deactivate_handoff(session_id: str):
    """Resume AI agent for this session (called by realtor dashboard)."""
    update_lead_state(session_id, {
        "handoff_active": False,
        "handoff_reason": None,
        "handoff_resumed_at": datetime.utcnow().isoformat()
    })


def get_handoff_context(session_id: str) -> dict:
    """Return full lead context for the human agent taking over."""
    history = get_history(session_id)
    lead_state = get_lead_state(session_id)

    transcript = "\n".join([
        f"{'Lead' if m['role'] == 'user' else 'AI'}: {m['content']}"
        for m in history[-10:]
    ])

    return {
        "session_id":        session_id,
        "lead":              lead_state,
        "recent_transcript": transcript,
        "handoff_reason":    lead_state.get("handoff_reason"),
        "handoff_at":        lead_state.get("handoff_at")
    }


# ─────────────────────────────────────────────
# NOTIFY REALTOR VIA N8N
# ─────────────────────────────────────────────

def _notify_realtor_handoff(session_id: str, reason: HandoffReason):
    """
    Fires a webhook to n8n which then:
    - Sends SMS/email to realtor with full transcript
    - Creates task in CRM
    - Sends Slack alert
    """
    N8N_WEBHOOK_URL = os.getenv(
        "N8N_WEBHOOK_URL", "http://localhost:5678/webhook/propagent"
    )
    context = get_handoff_context(session_id)

    try:
        httpx.post(N8N_WEBHOOK_URL, json={
            "event_type": "human_handoff_required",
            "session_id": session_id,
            "reason":     reason.value,
            "context":    context
        }, timeout=5)
    except Exception as e:
        print(f"Handoff notification failed: {e}")