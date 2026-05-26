"""SourceAgent extracts the departure city from a user utterance."""
from __future__ import annotations

import re

from .base import ChildAgent

# Tiny known-airports table. Extend as needed.
KNOWN_CITIES = {
    "delhi": "DEL", "del": "DEL",
    "mumbai": "BOM", "bombay": "BOM", "bom": "BOM",
    "bangalore": "BLR", "bengaluru": "BLR", "blr": "BLR",
    "chennai": "MAA", "maa": "MAA",
    "hyderabad": "HYD", "hyd": "HYD",
    "kolkata": "CCU", "ccu": "CCU",
}


def _normalise(token: str) -> str | None:
    return KNOWN_CITIES.get(token.lower())


class SourceAgent(ChildAgent):
    name = "source"

    def extract(self, utterance: str) -> str | None:
        text = utterance.lower()
        # "from X" / "departing X" / "leaving X"
        m = re.search(r"(?:from|departing|leaving|out of)\s+([a-z]+)", text)
        if m:
            code = _normalise(m.group(1))
            if code:
                return code
        # Fallback: first known city in the sentence
        for token in re.findall(r"[a-z]+", text):
            code = _normalise(token)
            if code:
                return code
        return None
