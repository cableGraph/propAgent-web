# PropAgent Systems

> An autonomous AI agent that replaces manual realtor follow-up — qualifying leads, booking showings, and handling voice calls 24/7 across chat, SMS, WhatsApp, and phone.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=flat-square&logo=typescript&logoColor=white)
![Rust](https://img.shields.io/badge/Rust-WASM-CE422B?style=flat-square&logo=rust&logoColor=white)
![n8n](https://img.shields.io/badge/n8n-Automation-EA4B71?style=flat-square&logo=n8n&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLaMA_3.3_70B-F55036?style=flat-square)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-7-DC382D?style=flat-square&logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## What is PropAgent?

PropAgent is a full-stack AI agent platform built for real estate professionals. Instead of a realtor manually responding to every inquiry, PropAgent's AI handles the entire lead lifecycle autonomously:

- **Responds instantly** to leads from any channel — website chat, SMS, WhatsApp, or phone call
- **Qualifies leads** by naturally collecting budget, pre-approval status, timeline, and property interest
- **Books showings** by checking real calendar availability and creating confirmed appointments
- **Follows up** on cold leads automatically on a daily schedule
- **Escalates to a human** when it detects frustration, legal questions, or high-value situations
- **Notifies the realtor** via email and SMS whenever something important happens

The agent is built on a true agentic loop — it doesn't just respond with text, it calls tools, makes decisions, persists state, and triggers downstream automations.

---

## Live Demo

```
Lead:    "Hi, I'm interested in 123 Main St"
Agent:   "That's great! 123 Main St is still available.
          Before we book a viewing, could you tell me
          your name and whether you're pre-approved
          for a mortgage?"

Lead:    "I'm John, and yes I'm pre-approved"
Agent:   "Perfect John! I have Thursday at 2:00 PM
          or 4:30 PM available. Which works better?"

Lead:    "Thursday 2pm works"
Agent:   "Confirmed! Your showing is booked for
          Thursday at 2:00 PM. A confirmation has
          been sent to your email."
```

All of this happens automatically — no realtor involved until the showing.
live at https://prop-agent-web.vercel.app/

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      Channels                           │
│  Chat Widget · SMS · WhatsApp · Voice Call · Email      │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│                   n8n Workflow                          │
│  Webhook → Switch → Routes by event_type               │
│  Schedule Trigger → Daily follow-up cron               │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│                FastAPI Backend                          │
│  /chat · /webhook/n8n · /twilio/sms                    │
│  /twilio/whatsapp · /voice/incoming · /auth/*          │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│                  Agent Core                             │
│  agent.py — Agentic tool-use loop                      │
│  Groq LLaMA 3.3 70B (or Claude as drop-in)            │
└────────┬──────────────────────────┬────────────────────┘
         │                          │
┌────────▼────────┐      ┌──────────▼──────────────────┐
│     Tools       │      │         Memory              │
│  qualify_lead   │      │  Redis (session state)      │
│  book_showing   │      │  PostgreSQL (persistence)   │
│  check_calendar │      └─────────────────────────────┘
│  notify_realtor │
└─────────────────┘
```

---

## Tech Stack

### AI / LLM
| | |
|---|---|
| **Groq** | Primary LLM provider — LLaMA 3.3 70B  |
| **Anthropic Claude** | Production drop-in replacement |
| **Agentic loop** | Tool-use, multi-step reasoning, memory-aware |
| **Deepgram** | Speech-to-text for voice calls |
| **ElevenLabs** | Text-to-speech — natural human voice output |

### Backend
| | |
|---|---|
| **Python 3.12** | Core language |
| **FastAPI** | REST API framework |
| **SQLAlchemy** | ORM + database management |
| **PostgreSQL 16** | Lead and conversation persistence |
| **Redis 7** | Session memory and conversation history |
| **JWT** | Multi-tenant realtor authentication |

### Automation
| | |
|---|---|
| **n8n** | Visual workflow automation (self-hosted) |
| **Twilio** | SMS, WhatsApp, and inbound voice calls |
| **Google Calendar** | Real availability checking and booking |
| **Calendly** | Alternative booking provider |

### Frontend
| | |
|---|---|
| **React 18** | UI framework |
| **TypeScript** | Type safety |
| **Vite** | Build tool and dev server |
| **Rust + WebAssembly** | High-performance browser logic |
| **Tailwind CSS** | Utility-first styling |
| **Framer Motion** | Animations and transitions |

### Infrastructure
| | |
|---|---|
| **Docker Compose** | Local development stack |
| **Railway** | Cloud deployment |

---

## Project Structure

```
propagent/
├── backend/                    # Python FastAPI agent
│   ├── main.py                 # API entry point + all routes
│   ├── agent.py                # Core AI agent loop (Groq/Claude)
│   ├── tools.py                # Agent tools — qualify, book, notify
│   ├── memory.py               # Redis conversation memory
│   ├── database.py             # PostgreSQL schema + connection
│   ├── models.py               # Pydantic request/response schemas
│   ├── auth.py                 # JWT auth + multi-tenant realtors
│   ├── channels.py             # Twilio SMS + WhatsApp handlers
│   ├── handoff.py              # Human escalation detection + logic
│   ├── calendar_integration.py # Google Calendar + Calendly
│   ├── voice.py                # Voice call handler (STT → Agent → TTS)
│   └── requirements.txt
│
├── frontend/                   # React + WASM landing page + chat widget
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatWidget.tsx  # Live floating chat widget
│   │   │   ├── Dashboard.tsx   # Realtor dashboard
│   │   │   └── LeadCard.tsx    # Lead display component
│   │   ├── hooks/
│   │   │   ├── useChat.ts      # Chat API hook
│   │   │   └── useWasm.ts      # WASM module hook
│   │   └── App.tsx             # Landing page
│   └── wasm-crate/             # Rust WASM module
│       └── src/lib.rs
│
├── n8n/
│   └── workflow.json           # Import this into n8n
│
└── docker-compose.yml          # Starts postgres + redis + n8n
```

---

## Getting Started

### Prerequisites
- Python 3.12+
- Node.js 18+
- Rust + wasm-pack
- Docker Desktop

### 1. Clone the repo

```bash
git clone https://github.com/yourusername/propagent.git
cd propagent
```

### 2. Start infrastructure

```bash
docker-compose up -d postgres redis n8n
```

### 3. Set up backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # Fill in your API keys
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Set up frontend

```bash
cd frontend
pnpm install                    # or npm install
echo "VITE_API_URL=http://localhost:8000" > .env
pnpm run dev
```

### 5. Import n8n workflow

1. Open `http://localhost:5678`
2. Menu → Import from File → select `n8n/workflow.json`
3. Add credentials (Gmail, Twilio, Postgres)
4. Click **Publish** to activate

### 6. Open the app

```
http://localhost:3000
```

You'll see the PropAgent landing page with a live chat widget connected to your AI agent.

---

## Environment Variables

```env
# Required
GROQ_API_KEY=                   # Free at console.groq.com
DATABASE_URL=postgresql://user:password@localhost:5432/propagent
REDIS_URL=redis://localhost:6379
JWT_SECRET_KEY=                 # Any long random string
N8N_WEBHOOK_SECRET=             # Must match n8n Header Auth credential

# Twilio (SMS + WhatsApp + Voice)
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_SMS_NUMBER=
TWILIO_WHATSAPP_NUMBER=

# Voice
DEEPGRAM_API_KEY=               # Free at deepgram.com
ELEVENLABS_API_KEY=             # Free tier at elevenlabs.io
ELEVENLABS_VOICE_ID=            # Default: Rachel (21m00Tcm4TlvDq8ikWAM)

# Calendar
CALENDAR_PROVIDER=google        # or "calendly"
GOOGLE_SERVICE_ACCOUNT_JSON=service_account.json
GOOGLE_CALENDAR_EMAIL=

# Optional — swap to Claude for production
ANTHROPIC_API_KEY=
```

---

## How the Agent Works

The agent runs a continuous tool-use loop on every message:

```python
while True:
    response = llm.chat(history, tools=TOOLS)

    if response.finish_reason == "tool_call":
        result = execute_tool(response.tool_name, response.tool_args)
        history.append(tool_result)
        # Loop continues — LLM sees tool result and decides next step

    elif response.finish_reason == "stop":
        return response.text  # Final reply to lead
```

**Available tools:**
- `qualify_lead` — saves lead data to Redis + Postgres as it's collected
- `check_property_availability` — queries property database
- `get_available_slots` — calls Google Calendar freebusy API
- `book_showing` — creates calendar event + fires n8n webhook
- `notify_realtor` — fires n8n webhook with event + context

**Human handoff triggers automatically when:**
- Lead says "speak to a human" / "real agent"
- Legal questions detected ("contract", "disclosure", "lawyer")
- Offer/negotiation detected ("make an offer", "counter offer")
- Lead frustration detected ("not helping", "useless")
- High-value budget detected ($1M+)
- Confusion loop detected (5+ short messages in a row)

---

## Voice Agent

Leads can call a Twilio phone number and talk to the AI directly:

```
Lead calls → Twilio → /voice/incoming
→ Agent generates greeting → ElevenLabs TTS → plays to lead
→ Lead speaks → Twilio STT → /voice/respond
→ run_agent() → same brain as chat
→ ElevenLabs TTS → plays reply → loop continues
→ Lead hangs up → session saved
```

Set your Twilio voice webhook to:
```
https://your-domain.com/voice/incoming
```

---

## n8n Workflow

The workflow handles 5 event types from a single webhook:

| Event | What happens |
|---|---|
| `new_lead` | Validate → send to agent → save to DB → welcome SMS |
| `follow_up` | Pick follow-up message → send to agent → SMS lead |
| `showing_booked` | Confirmation email to lead + realtor → update DB → 23h reminder |
| `human_handoff_required` | Urgent email + SMS to realtor with full transcript |
| `hot_lead` | Priority SMS to realtor |

A separate **Schedule Trigger** runs daily at 9am for automated follow-ups on cold leads.

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| POST | `/chat` | Main chat endpoint for web widget |
| POST | `/webhook/n8n` | Receives triggers from n8n |
| POST | `/twilio/sms` | Inbound SMS handler |
| POST | `/twilio/whatsapp` | Inbound WhatsApp handler |
| POST | `/voice/incoming` | Inbound voice call handler |
| POST | `/voice/respond` | Voice conversation continuation |
| POST | `/auth/register` | Create realtor account |
| POST | `/auth/login` | Get JWT token |
| GET | `/auth/me` | Get current realtor profile |
| GET | `/handoff/{id}/context` | Get handoff context for realtor |
| POST | `/handoff/{id}/resume` | Resume AI after human takeover |
| GET | `/health` | Health check |

Full interactive docs available at `http://localhost:8000/docs`

---

## Deploying to Railway

```bash
npm install -g @railway/cli
railway login
cd propagent
railway init
railway up
```

Update `BASE_URL` in your `.env` to your Railway URL after deploy.

---


## Contributing

Pull requests are welcome. For major changes please open an issue first.

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/voice-improvements`)
3. Commit your changes (`git commit -m 'Add multilingual voice support'`)
4. Push to the branch (`git push origin feature/voice-improvements`)
5. Open a Pull Request

---

## License

MIT — see [LICENSE](LICENSE) for details.

---

## Topics

`ai-agent` `real-estate` `fastapi` `react` `typescript` `rust` `webassembly` `n8n` `twilio` `groq` `llama` `anthropic` `claude` `llm` `automation` `voice-agent` `deepgram` `elevenlabs` `postgresql` `redis` `docker` `python` `proptech` `lead-generation` `chatbot`
