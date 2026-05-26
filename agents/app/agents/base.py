"""Abstract child agent. Each child agent is responsible for extracting
exactly one slot from a user utterance.

Implementations are intentionally rule-based so the system runs without
external LLM credentials. The interface is shaped so an LLM-backed
implementation can be swapped in transparently.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class ChildAgent(ABC):
    name: str = "child"

    @abstractmethod
    def extract(self, utterance: str) -> Any | None:
        """Return the extracted value, or None if not found in the utterance."""
        raise NotImplementedError
