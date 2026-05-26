"""DateAgent extracts the travel date from a user utterance.

Recognises ISO dates (YYYY-MM-DD), "today", "tomorrow", "in N days",
and natural phrasing like "on 2026-06-12".
"""
from __future__ import annotations

import re
from datetime import date, timedelta

from dateutil import parser as dateparser

from .base import ChildAgent


class DateAgent(ChildAgent):
    name = "travel_date"

    def extract(self, utterance: str) -> date | None:
        text = utterance.lower().strip()

        if "today" in text:
            return date.today()
        if "tomorrow" in text:
            return date.today() + timedelta(days=1)

        m = re.search(r"in\s+(\d+)\s+day", text)
        if m:
            return date.today() + timedelta(days=int(m.group(1)))

        # Try common explicit formats
        m = re.search(r"\d{4}-\d{2}-\d{2}", text)
        if m:
            try:
                return dateparser.parse(m.group(0)).date()
            except (ValueError, OverflowError):
                pass

        # Last resort: dateutil's fuzzy parsing
        try:
            parsed = dateparser.parse(text, fuzzy=True, default=None)
            if parsed:
                return parsed.date()
        except (ValueError, OverflowError, TypeError):
            pass
        return None
