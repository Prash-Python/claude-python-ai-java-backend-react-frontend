"""DestinationAgent extracts the arrival city from a user utterance."""
from __future__ import annotations

import re

from .base import ChildAgent
from .source_agent import KNOWN_CITIES, _normalise


class DestinationAgent(ChildAgent):
    name = "destination"

    def extract(self, utterance: str) -> str | None:
        text = utterance.lower()
        m = re.search(r"(?:to|towards|->|for)\s+([a-z]+)", text)
        if m:
            code = _normalise(m.group(1))
            if code:
                return code
        # Fallback: last known city, assuming "from X to Y" leaves Y at the end
        codes = [_normalise(t) for t in re.findall(r"[a-z]+", text)]
        codes = [c for c in codes if c]
        if len(codes) >= 2:
            return codes[-1]
        return None
