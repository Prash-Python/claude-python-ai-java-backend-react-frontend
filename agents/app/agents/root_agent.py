"""Root orchestrator agent.

Owns the conversation. On every user turn it:
  1. Hands the utterance to every child agent that has an unfilled slot.
  2. Updates the session state with anything that was extracted.
  3. Either asks for the next missing slot, or - if all slots are full -
     dispatches the BookingAgent and reports the result.
"""
from __future__ import annotations

from typing import Any

from ..state import BookingSlots, get_session, reset_session
from .booking_agent import BookingAgent
from .date_agent import DateAgent
from .destination_agent import DestinationAgent
from .passenger_agent import PassengerAgent
from .seats_agent import SeatsAgent
from .source_agent import SourceAgent

PROMPTS = {
    "source": "Which city are you flying from? (e.g. DEL, BOM, BLR)",
    "destination": "Which city are you flying to?",
    "travel_date": "What date would you like to travel? (YYYY-MM-DD, 'tomorrow', 'in 3 days')",
    "seats": "How many seats do you need?",
    "passenger_name": "Whose name should the booking be under?",
}


class RootAgent:
    def __init__(self) -> None:
        self._extractors = {
            "source": SourceAgent(),
            "destination": DestinationAgent(),
            "travel_date": DateAgent(),
            "seats": SeatsAgent(),
            "passenger_name": PassengerAgent(),
        }
        self._booker = BookingAgent()

    async def handle(self, session_id: str, utterance: str) -> dict[str, Any]:
        if utterance.strip().lower() in {"reset", "start over", "restart"}:
            reset_session(session_id)
            return {
                "reply": "Conversation reset. " + PROMPTS["source"],
                "slots": BookingSlots().to_dict(),
                "done": False,
            }

        slots = get_session(session_id)

        # Run every child agent whose slot is still empty.
        for slot in slots.missing():
            value = self._extractors[slot].extract(utterance)
            if value is not None:
                setattr(slots, slot, value)

        missing = slots.missing()
        if missing:
            return {
                "reply": PROMPTS[missing[0]],
                "slots": slots.to_dict(),
                "done": False,
            }

        # All slots filled - delegate to BookingAgent.
        result = await self._booker.book(slots.to_dict())
        reset_session(session_id)

        if result.get("success"):
            reply = (
                f"Booking confirmed. PNR {result['pnr']} on flight "
                f"{result['flightNumber']}. Total: {result['totalPrice']}."
            )
        else:
            reply = result.get("message") or "Sorry, I could not complete the booking."

        return {
            "reply": reply,
            "slots": slots.to_dict(),
            "done": True,
            "booking": result,
        }
