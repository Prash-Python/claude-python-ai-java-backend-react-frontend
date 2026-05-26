"""FastAPI entrypoint exposing the root orchestrator agent."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .agents.root_agent import RootAgent

app = FastAPI(title="Airline Booking Agents", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_root = RootAgent()


class ChatRequest(BaseModel):
    sessionId: str
    message: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/agent/chat")
async def chat(req: ChatRequest) -> dict:
    return await _root.handle(req.sessionId, req.message)
