"""
channels.py
Handles inbound/outbound SMS and WhatsApp via Twilio.
"""

import os
from twilio.rest import Client
from twilio.request_validator import RequestValidator
from fastapi import Request, HTTPException
from dotenv import load_dotenv

load_dotenv()

TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_SMS_NUMBER = os.getenv("TWILIO_SMS_NUMBER")
TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER")

client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
validator = RequestValidator(TWILIO_AUTH_TOKEN)



def send_sms(to: str, body: str) -> str:
    """Send SMS to a lead's phone number."""
    message = client.messages.create(
        body=body,
        from_=TWILIO_SMS_NUMBER,
        to=to
    )
    return message.sid


def send_whatsapp(to: str, body: str) -> str:
    """Send WhatsApp message to a lead."""
    message = client.messages.create(
        body=body,
        from_=TWILIO_WHATSAPP_NUMBER,
        to=f"whatsapp:{to}"
    )
    return message.sid


def send_reply(channel: str, to: str, body: str):
    """Unified send — routes to SMS or WhatsApp automatically."""
    if channel == "whatsapp":
        return send_whatsapp(to, body)
    return send_sms(to, body)



async def handle_inbound_sms(request: Request) -> str:
    """
    Twilio calls this on SMS reply.
    Set webhook in Twilio console to:
    POST https://your-api.com/twilio/sms
    """
    _validate_twilio_request(request)
    form = await request.form()
    from_number = form.get("From", "")
    body = form.get("Body", "").strip()
    return await _process_inbound(from_number, body, "sms")


async def handle_inbound_whatsapp(request: Request) -> str:
    """
    Twilio calls this on WhatsApp reply.
    Set webhook in Twilio console to:
    POST https://your-api.com/twilio/whatsapp
    """
    _validate_twilio_request(request)
    form = await request.form()
    from_raw = form.get("From", "")
    from_number = from_raw.replace("whatsapp:", "")
    body = form.get("Body", "").strip()
    return await _process_inbound(from_number, body, "whatsapp")


async def _process_inbound(from_number: str, body: str, channel: str) -> str:
    """
    Core inbound handler:
    1. Maps phone number to session ID
    2. Runs agent
    3. Sends reply back on same channel
    """
    from agent import run_agent

    session_id = f"{channel}_{from_number.replace('+', '')}"
    result = run_agent(session_id=session_id, user_message=body)
    send_reply(channel, from_number, result["reply"])

    return '<?xml version="1.0" encoding="UTF-8"?><Response></Response>'


def _validate_twilio_request(request: Request):
    """Verify request came from Twilio."""
    signature = request.headers.get("X-Twilio-Signature", "")
    url = str(request.url)
    if not validator.validate(url, {}, signature):
        raise HTTPException(status_code=403, detail="Invalid Twilio signature")