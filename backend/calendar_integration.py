"""
calendar_integration.py
Supports Google Calendar and Calendly.
Set CALENDAR_PROVIDER=google or CALENDAR_PROVIDER=calendly in .env
"""

import os
import httpx
from datetime import datetime, timedelta
from dotenv import load_dotenv
from google.oauth2 import service_account
from googleapiclient.discovery import build

load_dotenv()

PROVIDER = os.getenv("CALENDAR_PROVIDER", "google")



def get_available_slots(preferred_date: str = None, realtor_id: str = None) -> list:
    """Return list of available slot strings."""
    if PROVIDER == "calendly":
        return _calendly_get_slots(realtor_id)
    return _google_get_slots(preferred_date, realtor_id)


def create_booking(
    property_address: str,
    datetime_slot: str,
    lead_name: str,
    lead_email: str,
    lead_phone: str,
    realtor_id: str = None
) -> dict:
    """Create a booking. Returns { success, event_id, confirmation }"""
    if PROVIDER == "calendly":
        return _calendly_create_booking(lead_name, lead_email, datetime_slot)
    return _google_create_event(
        property_address, datetime_slot,
        lead_name, lead_email, lead_phone, realtor_id
    )



def _get_google_service(realtor_id: str = None):
    """Build Google Calendar service using service account."""
    creds_path = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON", "service_account.json")
    scopes = ["https://www.googleapis.com/auth/calendar"]
    credentials = service_account.Credentials.from_service_account_file(
        creds_path, scopes=scopes
    )
    calendar_email = os.getenv("GOOGLE_CALENDAR_EMAIL")
    if calendar_email:
        credentials = credentials.with_subject(calendar_email)
    return build("calendar", "v3", credentials=credentials)


def _google_get_slots(preferred_date: str = None, realtor_id: str = None) -> list:
    """Query Google Calendar freebusy and return open slots."""
    service = _get_google_service(realtor_id)
    calendar_id = os.getenv("GOOGLE_CALENDAR_ID", "primary")

    now = datetime.utcnow()
    end = now + timedelta(days=7)

    body = {
        "timeMin": now.isoformat() + "Z",
        "timeMax": end.isoformat() + "Z",
        "items": [{"id": calendar_id}]
    }
    result = service.freebusy().query(body=body).execute()
    busy = result["calendars"][calendar_id]["busy"]

    candidate_hours = [(10, 0), (14, 0), (16, 30)]
    slots = []

    for day_offset in range(1, 8):
        day = (now + timedelta(days=day_offset)).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        for hour, minute in candidate_hours:
            slot_start = day.replace(hour=hour, minute=minute)
            slot_end = slot_start + timedelta(hours=1)

            is_busy = any(
                datetime.fromisoformat(b["start"].replace("Z", "")) < slot_end and
                datetime.fromisoformat(b["end"].replace("Z", "")) > slot_start
                for b in busy
            )
            if not is_busy:
                slots.append(slot_start.strftime("%A %B %d at %-I:%M %p"))
            if len(slots) >= 5:
                break
        if len(slots) >= 5:
            break

    return slots


def _google_create_event(
    property_address: str,
    datetime_slot: str,
    lead_name: str,
    lead_email: str,
    lead_phone: str,
    realtor_id: str = None
) -> dict:
    """Create a Google Calendar event for a property showing."""
    service = _get_google_service(realtor_id)
    calendar_id = os.getenv("GOOGLE_CALENDAR_ID", "primary")
    realtor_email = os.getenv("REALTOR_EMAIL", "realtor@example.com")

    try:
        start_dt = datetime.strptime(datetime_slot, "%A %B %d at %I:%M %p")
        start_dt = start_dt.replace(year=datetime.utcnow().year)
    except Exception:
        start_dt = datetime.utcnow() + timedelta(days=1)

    end_dt = start_dt + timedelta(hours=1)

    event = {
        "summary": f"Property Showing — {property_address}",
        "description": (
            f"Lead: {lead_name}\n"
            f"Phone: {lead_phone}\n"
            f"Email: {lead_email}\n"
            f"Property: {property_address}\n"
            f"Booked via PropAgent AI"
        ),
        "start": {"dateTime": start_dt.isoformat(), "timeZone": "America/New_York"},
        "end": {"dateTime": end_dt.isoformat(), "timeZone": "America/New_York"},
        "attendees": [
            {"email": lead_email, "displayName": lead_name},
            {"email": realtor_email, "displayName": "Your Realtor"},
        ],
        "reminders": {
            "useDefault": False,
            "overrides": [
                {"method": "email", "minutes": 60},
                {"method": "popup", "minutes": 30},
            ]
        },
        "sendUpdates": "all"
    }

    created = service.events().insert(calendarId=calendar_id, body=event).execute()
    return {
        "success": True,
        "event_id": created["id"],
        "confirmation": f"Showing booked for {datetime_slot}. Confirmation sent to {lead_email}."
    }



def _calendly_get_slots(realtor_id: str = None) -> list:
    """Get available slots from Calendly event type."""
    api_key = os.getenv("CALENDLY_API_KEY")
    event_type_uuid = os.getenv("CALENDLY_EVENT_TYPE_UUID")

    now = datetime.utcnow()
    end = now + timedelta(days=7)

    url = "https://api.calendly.com/event_type_available_times"
    headers = {"Authorization": f"Bearer {api_key}"}
    params = {
        "event_type": f"https://api.calendly.com/event_types/{event_type_uuid}",
        "start_time": now.isoformat() + "Z",
        "end_time": end.isoformat() + "Z"
    }

    resp = httpx.get(url, headers=headers, params=params)
    data = resp.json()

    slots = []
    for slot in data.get("collection", [])[:5]:
        start = datetime.fromisoformat(slot["start_time"].replace("Z", ""))
        slots.append(start.strftime("%A %B %d at %-I:%M %p"))

    return slots


def _calendly_create_booking(lead_name: str, lead_email: str, datetime_slot: str) -> dict:
    """Generate a pre-filled Calendly scheduling link."""
    scheduling_url = os.getenv("CALENDLY_SCHEDULING_URL")
    prefilled = f"{scheduling_url}?name={lead_name}&email={lead_email}"
    return {
        "success": True,
        "event_id": None,
        "confirmation": f"Here's your direct booking link: {prefilled}"
    }