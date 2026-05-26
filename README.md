# Airline Booking Assistant

A conversational airline booking app where a **root agent** orchestrates a team
of **child agents** to gather travel details from the user, then books a ticket
through a Java backend backed by Postgres.

## Stack

| Tier      | Tech                                                  | Port |
|-----------|-------------------------------------------------------|------|
| Frontend  | React 18 + Vite (chat UI)                             | 3000 |
| Backend   | Java 25, Spring Boot 3.5, Hibernate, Spring Data JPA  | 8080 |
| Agents    | Python 3.12, FastAPI, httpx                           | 8000 |
| Database  | PostgreSQL 16                                          | 5432 |

## Architecture

```
React UI  --HTTP-->  Java backend  --HTTP-->  Python agent service
                                                    |
                                                    v
                                              RootAgent
                                                    |
            +-----------------+-----------------+----+----+-------------------+
            v                 v                 v         v                   v
       SourceAgent     DestinationAgent     DateAgent  SeatsAgent      PassengerAgent
                                                                              |
                                                                              v
                                                                       BookingAgent
                                                                              |
                                                          (calls Java POST /api/bookings)
```

## Run with Docker

```bash
docker compose up --build
```

Then open http://localhost:3000.

## Documentation

- [docs/architecture.md](docs/architecture.md) - end-to-end request flow
- [docs/java-backend.md](docs/java-backend.md) - backend internals
- [docs/python-agents.md](docs/python-agents.md) - root + child agents
- [docs/react-frontend.md](docs/react-frontend.md) - frontend behaviour
