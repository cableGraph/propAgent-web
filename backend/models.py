from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ChatMessage(BaseModel):
    role: str  
    content: str


class ChatRequest(BaseModel):
    session_id: str
    message: str
    lead_phone: Optional[str] = None
    lead_email: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    session_id: str
    action_taken: Optional[str] = None 


class Lead(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    interested_property: Optional[str] = None
    pre_approved: Optional[bool] = None
    preferred_date: Optional[str] = None
    status: str = "new"  


class WebhookPayload(BaseModel):
    """Payload n8n sends to trigger the agent"""
    trigger_type: str  
    session_id: str
    message: Optional[str] = None
    lead: Optional[Lead] = None
    metadata: Optional[dict] = None