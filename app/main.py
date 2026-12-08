from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.database import get_connection, initialize_database
from app.services.conversation_engine import conversation_engine

STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="AI Voice Calling Platform",
    description="A portfolio demonstration of lead management and simulated voice-call workflows.",
    version="1.0.0",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class LeadCreate(BaseModel):
    lead_id: str = Field(min_length=3, max_length=30)
    name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=5, max_length=30)
    property_interest: str = Field(min_length=2, max_length=100)
    budget: int | None = Field(default=None, ge=0)


class CallRequest(BaseModel):
    lead_id: str
    message: str = Field(
        default="Hello! I'm following up on your property enquiry.",
        max_length=500,
    )


class ConversationStart(BaseModel):
    lead_id: str


class ConversationMessage(BaseModel):
    session_id: str
    message: str = Field(min_length=1, max_length=1000)


@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "healthy", "service": "AI Voice Calling Platform"}


@app.get("/api/leads")
def list_leads():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM leads ORDER BY lead_id").fetchall()
    return [dict(row) for row in rows]


@app.post("/api/leads", status_code=201)
def create_lead(payload: LeadCreate):
    with get_connection() as conn:
        exists = conn.execute(
            "SELECT 1 FROM leads WHERE lead_id = ?", (payload.lead_id,)
        ).fetchone()
        if exists:
            raise HTTPException(status_code=409, detail="Lead ID already exists")
        conn.execute("""
            INSERT INTO leads (lead_id, name, phone, property_interest, budget, status)
            VALUES (?, ?, ?, ?, ?, 'new')
        """, (
            payload.lead_id, payload.name, payload.phone,
            payload.property_interest, payload.budget
        ))
    return {"message": "Lead created", "lead_id": payload.lead_id}


@app.get("/api/calls")
def list_calls():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM calls ORDER BY created_at DESC").fetchall()
    return [dict(row) for row in rows]


@app.post("/api/calls/start", status_code=201)
def start_simulated_call(payload: CallRequest):
    with get_connection() as conn:
        lead = conn.execute(
            "SELECT * FROM leads WHERE lead_id = ?", (payload.lead_id,)
        ).fetchone()
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")

        call = {
            "call_id": str(uuid4()),
            "lead_id": lead["lead_id"],
            "customer_name": lead["name"],
            "phone": lead["phone"],
            "message": payload.message,
            "status": "simulated",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "result": "Simulation only: no phone call was placed.",
        }
        conn.execute("""
            INSERT INTO calls (
                call_id, lead_id, customer_name, phone, message,
                status, created_at, result
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, tuple(call.values()))
    return call


@app.post("/api/conversations/start")
def start_conversation(payload: ConversationStart):
    with get_connection() as conn:
        lead = conn.execute(
            "SELECT * FROM leads WHERE lead_id = ?", (payload.lead_id,)
        ).fetchone()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return conversation_engine.start_session(payload.lead_id, lead["name"])


@app.post("/api/conversations/message")
def send_conversation_message(payload: ConversationMessage):
    try:
        return conversation_engine.process_message(payload.session_id, payload.message)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc).strip("'"))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/conversations/{session_id}")
def get_conversation(session_id: str):
    try:
        return conversation_engine.get_session(session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Conversation session not found")
