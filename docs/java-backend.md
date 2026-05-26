# Java Backend

Java 25, Spring Boot 3.5, Hibernate (via Spring Data JPA), PostgreSQL.

## Layout

```
backend/
  pom.xml
  Dockerfile
  src/main/resources/application.yml
  src/main/java/com/airline/booking/
    BookingApplication.java        Spring Boot entrypoint + flight seeder
    chat/ChatController.java       proxies /api/chat to Python agents
    flight/Flight.java             @Entity for flights
    flight/FlightRepository.java   JpaRepository<Flight, Long>
    flight/FlightController.java   GET /api/flights?source=&destination=&date=
    booking/Booking.java           @Entity for bookings
    booking/BookingRepository.java JpaRepository<Booking, Long>
    booking/BookingRequest.java    record - inbound DTO with bean validation
    booking/BookingResponse.java   record - outbound DTO
    booking/BookingService.java    @Transactional reserve-and-decrement logic
    booking/BookingController.java POST /api/bookings
```

## Endpoints

| Method | Path                | Body / Params                                                                | Purpose |
|--------|---------------------|------------------------------------------------------------------------------|---------|
| POST   | `/api/chat`         | `{ sessionId, message }`                                                     | Forward to Python root agent |
| GET    | `/api/flights`      | `source`, `destination`, `date` (`YYYY-MM-DD`)                               | List flights |
| POST   | `/api/bookings`     | `{ source, destination, travelDate, seats, passengerName }`                  | Reserve seats and return PNR |

### `BookingService.book` activity

1. Find candidate flights with `findBySourceIgnoreCaseAndDestinationIgnoreCaseAndTravelDate`.
2. Pick the first whose `seatsAvailable >= seats`. If none -> return `BookingResponse.failure(...)`.
3. Decrement `seatsAvailable` and `save` the flight.
4. Persist a new `Booking` with a generated `PNR-XXXXXXXX`, the flight id, the passenger name, the seat count, and `createdAt = Instant.now()`.
5. Return `BookingResponse(success=true, pnr, flightNumber, totalPrice = price * seats)`.

The whole method is `@Transactional` so a Hibernate flush failure rolls back the seat decrement.

## Configuration

`application.yml` reads three environment variables:

| Variable                     | Default                                              |
|------------------------------|------------------------------------------------------|
| `SPRING_DATASOURCE_URL`      | `jdbc:postgresql://postgres:5432/airline`            |
| `SPRING_DATASOURCE_USERNAME` | `airline`                                            |
| `SPRING_DATASOURCE_PASSWORD` | `airline`                                            |
| `AGENT_SERVICE_URL`          | `http://agents:8000`                                 |

Hibernate is set to `ddl-auto: update` so the `flights` and `bookings` tables are created on first boot. On startup `BookingApplication.seed` inserts four sample flights if the table is empty.

## Build & run locally

```bash
cd backend
mvn spring-boot:run
```

Or via Docker (multi-stage `eclipse-temurin:25` build):

```bash
docker build -t airline-backend .
docker run -p 8080:8080 \
  -e SPRING_DATASOURCE_URL=jdbc:postgresql://host.docker.internal:5432/airline \
  -e AGENT_SERVICE_URL=http://host.docker.internal:8000 \
  airline-backend
```
