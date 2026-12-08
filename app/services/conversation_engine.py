from __future__ import annotations

from typing import Any
from uuid import uuid4


class ConversationEngine:
    """Simple, provider-independent conversation demo.

    This is intentionally rule-based. It does not call an LLM or place phone calls.
    """

    def __init__(self) -> None:
        self.sessions: dict[str, dict[str, Any]] = {}

    def start_session(self, lead_id: str, customer_name: str) -> dict[str, Any]:
        session_id = f"conv_{uuid4().hex[:12]}"
        opening = (
            f"Hello {customer_name}! I'm following up on your property enquiry. "
            "Is this a good time to talk?"
        )
        self.sessions[session_id] = {
            "session_id": session_id,
            "lead_id": lead_id,
            "history": [{"role": "assistant", "content": opening}],
            "qualification": {
                "property_type": None,
                "budget": None,
                "location": None,
                "interested": None,
                "status": "in_progress",
            },
            "ended": False,
        }
        return {"session_id": session_id, "message": opening}

    def process_message(self, session_id: str, user_message: str) -> dict[str, Any]:
        session = self.sessions.get(session_id)
        if not session:
            raise KeyError("Conversation session not found")
        if session["ended"]:
            raise ValueError("This conversation has already ended")

        clean = user_message.strip()
        if not clean:
            raise ValueError("Message cannot be empty")

        session["history"].append({"role": "user", "content": clean})
        lowered = clean.lower()
        q = session["qualification"]

        if any(term in lowered for term in ("stop calling", "do not call", "don't call", "not interested")):
            q["interested"] = False
            q["status"] = "not_interested"
            response = "Understood. Thank you for your time. We will respect your preference."
            session["ended"] = True
        else:
            if any(term in lowered for term in ("yes", "sure", "okay", "interested")):
                q["interested"] = True

            # Basic demo extraction; a production system would use validated NLU/LLM extraction.
            import re
            money = re.search(r"(?:\$|usd\s*)\s?([\d,]+)|([\d,]+)\s?(?:usd|dollars)", lowered)
            if money:
                amount = money.group(1) or money.group(2)
                q["budget"] = int(amount.replace(",", ""))

            for kind in ("studio", "1-bedroom", "2-bedroom", "3-bedroom", "4-bedroom", "townhouse", "house", "condo"):
                if kind in lowered:
                    q["property_type"] = kind
                    break

            location_match = re.search(r"\b(?:in|near)\s+([a-z][a-z .'-]{2,40})", lowered)
            if location_match:
                q["location"] = location_match.group(1).strip(" .")

            if q["interested"] is False:
                response = "Thanks for letting me know. I won't continue with the property questions."
                q["status"] = "not_interested"
                session["ended"] = True
            elif q["property_type"] is None:
                response = "What type of property are you looking for, such as a 2-bedroom apartment or a house?"
            elif q["budget"] is None:
                response = "Thanks. What approximate budget would you like to stay within?"
            elif q["location"] is None:
                response = "And which area or location would you prefer?"
            else:
                response = (
                    "Thank you. I have the main details. A property specialist can follow up "
                    "to discuss suitable options. Is there anything else you'd like us to note?"
                )
                q["status"] = "qualified"

        session["history"].append({"role": "assistant", "content": response})
        return {
            "session_id": session_id,
            "response": response,
            "qualification": q,
            "ended": session["ended"],
            "history": session["history"],
        }

    def get_session(self, session_id: str) -> dict[str, Any]:
        session = self.sessions.get(session_id)
        if not session:
            raise KeyError("Conversation session not found")
        return session


conversation_engine = ConversationEngine()
