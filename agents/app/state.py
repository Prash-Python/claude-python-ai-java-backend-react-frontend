"""In-memory session state shared by the root agent across turns.

The root agent fills these slots one at a time by delegating to the
appropriate child agent. Once every slot is populated, the booking
agent is invoked.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import date
from typing import Optional, Dict


@dataclass
class BookingSlots:
    source: Optional[str] = None
    destination: Optional[str] = None
    travel_date: Optional[date] = None
    seats: Optional[int] = None
    passenger_name: Optional[str] = None

    def missing(self) -> list[str]:
        order = ["source", "destination", "travel_date", "seats", "passenger_name"]
        return [k for k in order if getattr(self, k) in (None, "", 0)]

    def to_dict(self) -> Dict:
        d = asdict(self)
        if self.travel_date:
            d["travel_date"] = self.travel_date.isoformat()
        return d


# Naive in-process session store. Swap for Redis in production.
_SESSIONS: Dict[str, BookingSlots] = {}


def get_session(session_id: str) -> BookingSlots:
    if session_id not in _SESSIONS:
        _SESSIONS[session_id] = BookingSlots()
    return _SESSIONS[session_id]


def reset_session(session_id: str) -> None:
    _SESSIONS.pop(session_id, None)
