import os
import tempfile
from pathlib import Path

# Use an isolated test database before importing the application.
tmp = tempfile.TemporaryDirectory()
os.environ["VOICEBOT_TEST_DB"] = str(Path(tmp.name) / "test.db")

import app.database as database
database.DB_PATH = Path(os.environ["VOICEBOT_TEST_DB"])

from fastapi.testclient import TestClient
from app.main import app


def test_health_and_leads():
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        leads = client.get("/api/leads").json()
        assert len(leads) >= 3


def test_simulated_call_is_persisted():
    with TestClient(app) as client:
        response = client.post("/api/calls/start", json={"lead_id": "LEAD001"})
        assert response.status_code == 201
        assert response.json()["status"] == "simulated"
        calls = client.get("/api/calls").json()
        assert any(c["call_id"] == response.json()["call_id"] for c in calls)


def test_conversation_flow():
    with TestClient(app) as client:
        started = client.post("/api/conversations/start", json={"lead_id": "LEAD001"})
        assert started.status_code == 200
        session_id = started.json()["session_id"]
        reply = client.post("/api/conversations/message", json={
            "session_id": session_id,
            "message": "Yes, I am interested in a 2-bedroom apartment"
        })
        assert reply.status_code == 200
        assert reply.json()["qualification"]["property_type"] == "2-bedroom"
