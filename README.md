# VoiceFlow — AI Voice Calling Platform (Portfolio Demo)

A standalone portfolio project demonstrating a lead-management API, persistent call records, a rule-based conversation prototype, and a lightweight dashboard.

## Important scope and safety note

- This repository is an independently structured demonstration using synthetic sample leads and fictional phone numbers.
- **No real phone calls are placed.** The call endpoint creates a simulated record only.
- The conversation engine is rule-based, not an LLM and not speech-enabled.
- It contains no government integrations, production credentials, government data, customer recordings, or copied production assets.
- Do not add confidential code, API keys, personal data, or assets you are not authorized to publish.

## Features

- FastAPI REST API and interactive Swagger documentation
- SQLite persistence for leads and simulated call history
- Create and list synthetic leads
- Simulated call workflow with unique call IDs
- English conversation prototype with session history and basic qualification extraction
- Responsive browser dashboard
- Automated API tests

## Requirements

- Python 3.10+
- Windows, macOS, or Linux

## Run on Windows PowerShell

```powershell
cd E:\AI-Voice-Portfolio
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload
```

If PowerShell blocks activation for this terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Open:
- Dashboard: http://127.0.0.1:8000/
- API docs: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

The SQLite database is created automatically at `data/voicebot.db`. It is intentionally excluded from Git.

## Example API calls

### List leads

`GET /api/leads`

### Create a lead

`POST /api/leads`

```json
{
  "lead_id": "LEAD004",
  "name": "Morgan Lee",
  "phone": "+15550001004",
  "property_interest": "2-bedroom apartment",
  "budget": 275000
}
```

### Simulate a call

`POST /api/calls/start`

```json
{
  "lead_id": "LEAD001",
  "message": "Hello, I'm following up on your property enquiry."
}
```

The response explicitly reports `status: simulated`.

### Start a conversation

`POST /api/conversations/start`

```json
{
  "lead_id": "LEAD001"
}
```

### Send a conversation message

`POST /api/conversations/message`

```json
{
  "session_id": "YOUR_SESSION_ID",
  "message": "Yes, I'm interested in a 2-bedroom apartment with a budget of $250,000 in Austin."
}
```

Conversation sessions are currently held in memory and reset when the application restarts. Lead and call records persist in SQLite.

## Run tests

```powershell
pytest -q
```

## Architecture

```text
Browser dashboard
       |
       v
FastAPI routes (app/main.py)
       |                  |
       v                  v
SQLite database     Conversation engine
(leads + calls)     (English rule-based demo)
```

## Roadmap

- Add an authorized LLM provider behind a provider interface
- Add speech-to-text and text-to-speech adapters
- Add a sandboxed telephony adapter with explicit consent and test numbers
- Persist conversation sessions and qualification outcomes
- Add authentication, rate limits, audit logs, and deployment configuration

## License

MIT — see `LICENSE`.
