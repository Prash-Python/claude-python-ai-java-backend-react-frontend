"""PassengerAgent extracts the passenger's name."""
from __future__ import annotations

import re

from .base import ChildAgent


class PassengerAgent(ChildAgent):
    name = "passenger_name"

    def extract(self, utterance: str) -> str | None:
        text = utterance.strip()
        m = re.search(r"(?:name(?:\s+is)?|i am|i'm|this is)\s+([A-Za-z][A-Za-z .'-]{1,40})", text, re.I)
        if m:
            return m.group(1).strip().title()
        # If the user replies with just a name (1-3 capitalised tokens)
        if re.fullmatch(r"[A-Za-z][A-Za-z .'-]{1,40}", text) and len(text.split()) <= 3:
            return text.title()
        return None
