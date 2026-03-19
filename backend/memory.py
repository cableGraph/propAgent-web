import redis
import json
import os
from dotenv import load_dotenv

load_dotenv()

r = redis.from_url(os.getenv("REDIS_URL"))
TTL = 60 * 60 * 24  


def get_history(session_id: str) -> list:
    """Retrieve conversation history for a session."""
    data = r.get(f"conv:{session_id}")
    if data:
        return json.loads(data)
    return []


def append_message(session_id: str, role: str, content: str):
    """Add a message to conversation history."""
    history = get_history(session_id)
    history.append({"role": role, "content": content})
    if len(history) > 20:
        history = history[-20:]
    r.setex(f"conv:{session_id}", TTL, json.dumps(history))


def clear_history(session_id: str):
    r.delete(f"conv:{session_id}")


def get_lead_state(session_id: str) -> dict:
    """Get collected lead data so far."""
    data = r.get(f"lead:{session_id}")
    if data:
        return json.loads(data)
    return {}


def update_lead_state(session_id: str, updates: dict):
    """Update lead qualification state."""
    state = get_lead_state(session_id)
    state.update(updates)
    r.setex(f"lead:{session_id}", TTL, json.dumps(state))