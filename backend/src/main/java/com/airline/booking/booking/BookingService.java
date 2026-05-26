package com.airline.booking.booking;

import com.airline.booking.flight.Flight;
import com.airline.booking.flight.FlightRepository;
import jakarta.transaction.Transactional;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.util.List;
import java.util.UUID;

/**
 * Books a seat on the first matching flight that has enough capacity.
 * Called by the BookingAgent (Python) once it has gathered all required slots.
 */
@Service
public class BookingService {

    private final FlightRepository flights;
    private final BookingRepository bookings;

    public BookingService(FlightRepository flights, BookingRepository bookings) {
        this.flights = flights;
        this.bookings = bookings;
    }

    @Transactional
    public BookingResponse book(BookingRequest req) {
        List<Flight> matches = flights.findBySourceIgnoreCaseAndDestinationIgnoreCaseAndTravelDate(
                req.source(), req.destination(), req.travelDate());

        Flight available = matches.stream()
                .filter(f -> f.getSeatsAvailable() >= req.seats())
                .findFirst()
                .orElse(null);

        if (available == null) {
            return BookingResponse.failure(
                    "No tickets available for %s -> %s on %s for %d seat(s)."
                            .formatted(req.source(), req.destination(), req.travelDate(), req.seats()));
        }

        available.setSeatsAvailable(available.getSeatsAvailable() - req.seats());
        flights.save(available);

        Booking booking = new Booking(
                null,
                "PNR-" + UUID.randomUUID().toString().substring(0, 8).toUpperCase(),
                available.getId(),
                req.passengerName(),
                req.seats(),
                Instant.now()
        );
        bookings.save(booking);

        return new BookingResponse(
                true,
                "Booking confirmed.",
                booking.getPnr(),
                available.getFlightNumber(),
                available.getPrice() * req.seats()
        );
    }
}
