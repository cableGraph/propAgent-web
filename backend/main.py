from fastapi import FastAPI, HTTPException, Header, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from sqlalchemy.orm import Session
import uuid
import os

from models import ChatRequest, ChatResponse, WebhookPayload
from agent import run_agent
from database import init_db, get_db
from memory import append_message, update_lead_state
from auth import (
    RealtorRegister, RealtorLogin, TokenResponse, RealtorProfile,
    register_realtor, login_realtor, get_current_realtor,
    update_realtor_config, RealtorDB
)
from channels import handle_inbound_sms, handle_inbound_whatsapp
from handoff import (
    check_handoff_needed, is_in_handoff_mode,
    activate_handoff, deactivate_handoff, get_handoff_context
)
from voice import router as voice_router

app = FastAPI(title="PropAgent API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(voice_router)


@app.on_event("startup")
def startup():
    init_db()


# ── AUTH ──────────────────────────────────────

@app.post("/auth/register", response_model=TokenResponse)
def register(data: RealtorRegister, db: Session = Depends(get_db)):
    return register_realtor(data, db)


@app.post("/auth/login", response_model=TokenResponse)
def login(data: RealtorLogin, db: Session = Depends(get_db)):
    return login_realtor(data, db)


@app.get("/auth/me", response_model=RealtorProfile)
def me(realtor: RealtorDB = Depends(get_current_realtor)):
    return RealtorProfile(
        id=realtor.id, email=realtor.email,
        full_name=realtor.full_name, agency=realtor.agency,
        config=realtor.config
    )


@app.patch("/auth/config")
def update_config(
    updates: dict,
    realtor: RealtorDB = Depends(get_current_realtor),
    db: Session = Depends(get_db)
):
    return update_realtor_config(realtor.id, updates, db)


# ── CHAT ─────────────────────────────────────

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    session_id = request.session_id

    if is_in_handoff_mode(session_id):
        return ChatResponse(
            reply="You're connected with a human agent. They'll respond shortly.",
            session_id=session_id, action_taken="in_handoff"
        )

    needs_handoff, reason = check_handoff_needed(session_id, request.message)
    if needs_handoff:
        message = activate_handoff(session_id, reason)
        return ChatResponse(
            reply=message, session_id=session_id,
            action_taken=f"handoff_{reason.value}"
        )

    try:
        result = run_agent(session_id=session_id, user_message=request.message)
        return ChatResponse(
            reply=result["reply"], session_id=session_id,
            action_taken=result.get("action_taken")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── TWILIO CHANNELS ───────────────────────────

@app.post("/twilio/sms")
async def twilio_sms(request: Request):
    twiml = await handle_inbound_sms(request)
    return Response(content=twiml, media_type="application/xml")


@app.post("/twilio/whatsapp")
async def twilio_whatsapp(request: Request):
    twiml = await handle_inbound_whatsapp(request)
    return Response(content=twiml, media_type="application/xml")


# ── HANDOFF ───────────────────────────────────

@app.get("/handoff/{session_id}/context")
def handoff_context(
    session_id: str,
    realtor: RealtorDB = Depends(get_current_realtor)
):
    return get_handoff_context(session_id)


@app.post("/handoff/{session_id}/resume")
def handoff_resume(
    session_id: str,
    realtor: RealtorDB = Depends(get_current_realtor)
):
    deactivate_handoff(session_id)
    return {"status": "ok", "message": "AI agent resumed."}


# ── N8N WEBHOOK ───────────────────────────────

@app.post("/webhook/n8n")
async def n8n_webhook(
    payload: WebhookPayload,
    x_webhook_secret: str = Header(None)
):
    if x_webhook_secret != os.getenv("N8N_WEBHOOK_SECRET"):
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

    session_id = payload.session_id or str(uuid.uuid4())

    if payload.trigger_type == "new_lead":
        if payload.lead:
            update_lead_state(session_id, payload.lead.dict(exclude_none=True))
        result = run_agent(session_id=session_id,
                           user_message="Hi, I'm interested in one of your properties.")

    elif payload.trigger_type == "follow_up":
        if is_in_handoff_mode(session_id):
            return {"status": "skipped", "reason": "in_handoff"}
        result = run_agent(session_id=session_id,
                           user_message=payload.message or "Just checking in — still looking?")

    elif payload.trigger_type == "inbound_message":
        needs_handoff, reason = check_handoff_needed(session_id, payload.message or "")
        if needs_handoff:
            msg = activate_handoff(session_id, reason)
            return {"status": "handoff", "reply": msg, "reason": reason}
        result = run_agent(session_id=session_id, user_message=payload.message or "")

    else:
        raise HTTPException(status_code=400, detail="Unknown trigger_type")

    return {
        "status": "ok", "session_id": session_id,
        "reply": result["reply"], "action_taken": result.get("action_taken")
    }


@app.get("/health")
def health():
    return {"status": "ok", "version": "2.0.0"}