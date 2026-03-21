"""
voice.py
Voice agent for PropAgent — handles inbound calls via Twilio.

Flow:
1. Lead calls your Twilio number
2. Twilio hits /voice/incoming → plays greeting, starts recording
3. Lead speaks → Twilio hits /voice/transcribed with audio
4. Deepgram converts speech to text
5. Text goes into run_agent() — same agent as chat
6. ElevenLabs converts reply to natural speech
7. Twilio plays audio back to lead
8. Loop continues until lead hangs up
"""

import os
import httpx
import tempfile
from fastapi import APIRouter, Request, Response, Form
from fastapi.responses import HTMLResponse
from twilio.twiml.voice_response import VoiceResponse, Gather
from dotenv import load_dotenv
from agent import run_agent

load_dotenv()

DEEPGRAM_API_KEY   = os.getenv("DEEPGRAM_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")  
BASE_URL           = os.getenv("BASE_URL", "http://localhost:8000")  # your public URL when deployed

router = APIRouter(prefix="/voice", tags=["voice"])


# ─────────────────────────────────────────────
# STEP 1 — Twilio calls this when lead calls in
# ─────────────────────────────────────────────

@router.post("/incoming")
async def incoming_call(request: Request):
    """
    Entry point for all inbound calls.
    Twilio webhook URL: https://your-domain.com/voice/incoming
    """
    form = await request.form()
    call_sid = form.get("CallSid", "")
    session_id = f"voice_{call_sid}"

    response = VoiceResponse()

    # Generate opening greeting via agent
    result = run_agent(
        session_id=session_id,
        user_message="[CALL_START] A lead just called. Greet them warmly and ask which property they're interested in. Keep it brief — 1-2 sentences max since this is a phone call."
    )
    greeting = result["reply"]

    # Convert greeting to speech and play it
    audio_url = await text_to_speech(greeting)

    if audio_url:
        response.play(audio_url)
    else:
        response.say(greeting, voice="Polly.Joanna")

    # Gather speech input from lead
    gather = Gather(
        input="speech",
        action=f"{BASE_URL}/voice/respond",
        method="POST",
        speech_timeout="auto",
        speech_model="phone_call",
        enhanced=True,
        language="en-US",
        action_on_empty_result=True
    )
    response.append(gather)

    # If no input gathered, redirect back
    response.redirect(f"{BASE_URL}/voice/incoming", method="POST")

    return Response(content=str(response), media_type="application/xml")


# ─────────────────────────────────────────────
# STEP 2 — Lead spoke, Twilio sends transcript
# ─────────────────────────────────────────────

@router.post("/respond")
async def voice_respond(
    request: Request,
    SpeechResult: str = Form(default=""),
    CallSid: str = Form(default=""),
    Confidence: str = Form(default="0")
):
    """
    Called after lead speaks.
    SpeechResult contains what Twilio's built-in STT heard.
    We can also use Deepgram for better accuracy.
    """
    session_id = f"voice_{CallSid}"
    response = VoiceResponse()

    # Use Deepgram if available, fallback to Twilio's built-in STT
    if SpeechResult:
        user_text = SpeechResult
    else:
        user_text = "I didn't catch that, could you repeat?"

    print(f"[VOICE] Session: {session_id} | Lead said: {user_text}")

    # Handle silence / empty input
    if not user_text.strip() or user_text == "I didn't catch that, could you repeat?":
        response.say(
            "I'm sorry, I didn't catch that. Could you please repeat?",
            voice="Polly.Joanna"
        )
        gather = Gather(
            input="speech",
            action=f"{BASE_URL}/voice/respond",
            method="POST",
            speech_timeout="auto",
            language="en-US"
        )
        response.append(gather)
        return Response(content=str(response), media_type="application/xml")

    # Check for hangup keywords
    hangup_words = ["bye", "goodbye", "hang up", "end call", "that's all", "thanks bye"]
    if any(word in user_text.lower() for word in hangup_words):
        result = run_agent(
            session_id=session_id,
            user_message=f"[CALL_END] Lead said: '{user_text}'. Give a warm goodbye — 1 sentence."
        )
        farewell = result["reply"]
        audio_url = await text_to_speech(farewell)
        if audio_url:
            response.play(audio_url)
        else:
            response.say(farewell, voice="Polly.Joanna")
        response.hangup()
        return Response(content=str(response), media_type="application/xml")

    # Run through your existing agent
    result = run_agent(
        session_id=session_id,
        user_message=f"[VOICE_CALL] {user_text}"
    )
    agent_reply = result["reply"]

    # Keep replies short for voice
    agent_reply = _truncate_for_voice(agent_reply)

    print(f"[VOICE] Agent reply: {agent_reply}")

    # Convert to speech
    audio_url = await text_to_speech(agent_reply)

    if audio_url:
        response.play(audio_url)
    else:
        response.say(agent_reply, voice="Polly.Joanna")

    # Continue conversation
    gather = Gather(
        input="speech",
        action=f"{BASE_URL}/voice/respond",
        method="POST",
        speech_timeout="auto",
        speech_model="phone_call",
        enhanced=True,
        language="en-US",
        action_on_empty_result=True
    )
    response.append(gather)
    response.redirect(f"{BASE_URL}/voice/respond", method="POST")

    return Response(content=str(response), media_type="application/xml")


# ─────────────────────────────────────────────
# STEP 3 (optional) — Deepgram for better STT
# Use this if Twilio's built-in STT isn't accurate enough
# ─────────────────────────────────────────────

async def transcribe_with_deepgram(audio_url: str) -> str:
    """
    Use Deepgram to transcribe audio from Twilio recording URL.
    More accurate than Twilio's built-in STT.
    """
    if not DEEPGRAM_API_KEY:
        return ""

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.deepgram.com/v1/listen",
            headers={
                "Authorization": f"Token {DEEPGRAM_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "url": audio_url,
                "model": "nova-2",
                "language": "en",
                "smart_format": True,
                "punctuate": True
            },
            timeout=30
        )
        data = response.json()
        try:
            return data["results"]["channels"][0]["alternatives"][0]["transcript"]
        except (KeyError, IndexError):
            return ""


# ─────────────────────────────────────────────
# TEXT TO SPEECH — ElevenLabs
# ─────────────────────────────────────────────

async def text_to_speech(text: str) -> str | None:
    """
    Convert text to speech using ElevenLabs.
    Returns a publicly accessible audio URL or None to fallback to Twilio TTS.
    """
    if not ELEVENLABS_API_KEY:
        return None

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}",
                headers={
                    "xi-api-key": ELEVENLABS_API_KEY,
                    "Content-Type": "application/json"
                },
                json={
                    "text": text,
                    "model_id": "eleven_turbo_v2",
                    "voice_settings": {
                        "stability": 0.5,
                        "similarity_boost": 0.75,
                        "style": 0.3,
                        "use_speaker_boost": True
                    }
                },
                timeout=30
            )

            if response.status_code == 200:
                # Save audio to a temp file and serve it
                # In production: upload to S3/Cloudinary and return public URL
                # For now: return None to use Twilio's built-in TTS
                # TODO: implement file hosting for audio
                return None

    except Exception as e:
        print(f"ElevenLabs TTS error: {e}")

    return None


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def _truncate_for_voice(text: str, max_chars: int = 300) -> str:
    """
    Keep voice responses short and natural.
    Cut at sentence boundary if too long.
    """
    if len(text) <= max_chars:
        return text

    # Try to cut at sentence boundary
    sentences = text.split(". ")
    result = ""
    for sentence in sentences:
        if len(result) + len(sentence) > max_chars:
            break
        result += sentence + ". "

    return result.strip() or text[:max_chars] + "..."


@router.get("/status")
async def voice_status():
    """Health check for voice endpoints."""
    return {
        "status": "ok",
        "deepgram": bool(DEEPGRAM_API_KEY),
        "elevenlabs": bool(ELEVENLABS_API_KEY),
        "base_url": BASE_URL
    }