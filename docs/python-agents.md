# Python Agent Service

Python 3.12, FastAPI, httpx. The service is a multi-agent system: a single
**root orchestrator** that owns the conversation, and a set of **child agents**
each responsible for extracting one piece of information.

## Layout

```
agents/
  requirements.txt
  Dockerfile
  app/
    main.py                 FastAPI app, exposes /health and /agent/chat
    state.py                BookingSlots dataclass + in-memory session store
    agents/
      base.py               ChildAgent ABC
      source_agent.py       SourceAgent  -> source IATA code
      destination_agent.py  DestinationAgent -> destination IATA code
      date_agent.py         DateAgent -> travel date
      seats_agent.py        SeatsAgent -> integer seat count
      passenger_agent.py    PassengerAgent -> passenger name
      booking_agent.py      BookingAgent -> calls Java POST /api/bookings
      root_agent.py         RootAgent -> orchestrates everything
```

## API

`POST /agent/chat`

```json
{ "sessionId": "sess-abcd1234", "message": "from Delhi to Mumbai tomorrow for 2" }
```

Response (slot still missing):

```json
{
  "reply": "Whose name should the booking be under?",
  "slots": { "source": "DEL", "destination": "BOM", "travel_date": "2026-05-27", "seats": 2, "passenger_name": null },
  "done": false
}
```

Response (booking complete):

```json
{
  "reply": "Booking confirmed. PNR PNR-3F8A2C11 on flight AI101. Total: 9000.0.",
  "slots": { ... },
  "done": true,
  "booking": { "success": true, "pnr": "PNR-3F8A2C11", "flightNumber": "AI101", "totalPrice": 9000.0 }
}
```

The user can also send `reset` / `restart` to clear the session.

## Root agent activity

`RootAgent.handle(session_id, utterance)`:

1. Handle the reset keyword if present.
2. `slots = get_session(session_id)` -> persistent across turns.
3. For every still-empty slot, run that slot's child agent against the latest utterance and store anything it returns.
4. If `slots.missing()` is non-empty, return the prompt for the first missing slot.
5. Otherwise, await `BookingAgent.book(slots)`, reset the session, and return the result.

This means a single user turn that contains every slot ("from DEL to BOM tomorrow 2 seats name Riya") completes in one round-trip; partial turns get a follow-up question.

## Child agents

Every child agent implements `ChildAgent.extract(utterance) -> value | None`:

| Agent             | Slot              | Strategy |
|-------------------|-------------------|----------|
| SourceAgent       | `source`          | regex `from\s+<city>` then a known-cities lookup |
| DestinationAgent  | `destination`     | regex `to\s+<city>`, fallback to last known city |
| DateAgent         | `travel_date`     | `today` / `tomorrow` / `in N days` / ISO regex / `dateutil` fuzzy |
| SeatsAgent        | `seats`           | first integer, fallback to number-words "one"-"ten" |
| PassengerAgent    | `passenger_name`  | regex `name is X` / `i'm X`, fallback to bare 1-3 word reply |

Implementations are deliberately rule-based so the system runs without an LLM
key. Replacing any one of them with an LLM call (or a function-calling model)
is a localised change behind the same `extract` contract.

## Booking agent

`BookingAgent.book(slots)` posts to `POST {BACKEND_URL}/api/bookings` with the
slot values renamed to the Java DTO field names (`travelDate`, `passengerName`).
Network or HTTP errors are caught and returned as a structured failure so the
root agent can surface them as natural language.

## Build & run

```bash
cd agents
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Or via Docker:

```bash
docker build -t airline-agents .
docker run -p 8000:8000 -e BACKEND_URL=http://host.docker.internal:8080 airline-agents
```
