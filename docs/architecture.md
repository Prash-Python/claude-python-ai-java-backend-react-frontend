# Architecture

## End-to-end request flow

1. **User types** a message in the React chat UI (e.g. "I want to fly from Delhi to Mumbai tomorrow for 2 people, my name is Riya").
2. **React** posts `{ sessionId, message }` to **`POST /api/chat`** on the Java backend.
3. **Java `ChatController`** is a thin proxy. It forwards the body to **`POST /agent/chat`** on the Python agent service.
4. **Python `RootAgent`** loads (or creates) the conversation state for `sessionId` and inspects which slots are still empty: `source`, `destination`, `travel_date`, `seats`, `passenger_name`.
5. For each empty slot, the root agent calls the corresponding **child agent's** `extract(utterance)` method. Anything returned is written into the slot.
6. If slots are still missing, the root agent returns a prompt asking for the next missing piece, plus the current slot snapshot.
7. Once every slot is filled, the root agent invokes the **`BookingAgent`**, which calls **`POST /api/bookings`** on the Java backend.
8. The Java `BookingService` searches for a matching `Flight` with enough `seatsAvailable`, decrements capacity, persists a `Booking`, and returns either a confirmation (with PNR + total) or a "no tickets" failure.
9. The result bubbles back to the user through Python -> Java -> React.

```
[Browser]
    |  POST /api/chat { sessionId, message }
    v
[Java backend]  ChatController --HTTP--> [Python agents]  /agent/chat
                                                  |
                                                  v
                                             RootAgent
                                                  |  asks each child for its slot
                          +----------+-------+----+----+--------+-----------+
                          v          v       v         v        v           v
                   SourceAgent  Destination DateAgent SeatsAgent Passenger BookingAgent
                                                                              |
                                                            POST /api/bookings v
                                                                          [Java backend]
                                                                                |
                                                                                v
                                                                       [Postgres flights/bookings]
```

## Why split it three ways?

- **React** is the only thing the user sees. It owns presentation and a session id.
- **Java** owns the source of truth (Postgres), enforces validation, and is the only service that touches the database. The agent service can never write directly to flights/bookings.
- **Python** owns conversational logic and is independent so it can be evolved (add new agents, swap to LLM-backed extractors) without rebuilding the backend.

## Session state

`sessionId` is generated client-side and sent on every chat call. On the Python side `app/state.py` holds an in-process dict keyed by `sessionId`. For multi-replica deployment, swap the dict for Redis without changing any agent code.

## Extending the system

- **Add a new slot** -> create a `ChildAgent`, register it in `RootAgent._extractors`, add a prompt in `PROMPTS`, and add the field to `BookingSlots`.
- **Swap to an LLM** -> reimplement any `ChildAgent.extract` to call your model. The interface stays the same.
- **More flights** -> seed Postgres or expose an admin endpoint on the Java backend.
