"""SeatsAgent extracts the number of seats requested."""
from __future__ import annotations

import re

from .base import ChildAgent

_WORD_NUMBERS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}


class SeatsAgent(ChildAgent):
    name = "seats"

    def extract(self, utterance: str) -> int | None:
        text = utterance.lower()
        m = re.search(r"(\d+)\s*(?:seat|ticket|passenger|person|people|pax)?", text)
        if m and int(m.group(1)) > 0:
            return int(m.group(1))
        for word, n in _WORD_NUMBERS.items():
            if re.search(rf"\b{word}\b", text):
                return n
        return None
