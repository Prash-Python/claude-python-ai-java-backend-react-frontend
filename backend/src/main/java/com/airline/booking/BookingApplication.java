package com.airline.booking;

import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.annotation.Bean;

import com.airline.booking.flight.Flight;
import com.airline.booking.flight.FlightRepository;

import java.time.LocalDate;

@SpringBootApplication
public class BookingApplication {

    public static void main(String[] args) {
        SpringApplication.run(BookingApplication.class, args);
    }

    /** Seeds a few flights so the agents have data to query against. */
    @Bean
    CommandLineRunner seed(FlightRepository repo) {
        return args -> {
            if (repo.count() > 0) return;
            repo.save(new Flight(null, "AI101", "DEL", "BOM", LocalDate.now().plusDays(1), 50, 4500.0));
            repo.save(new Flight(null, "AI102", "DEL", "BLR", LocalDate.now().plusDays(2), 30, 5200.0));
            repo.save(new Flight(null, "AI103", "BOM", "BLR", LocalDate.now().plusDays(3), 0,  6000.0));
            repo.save(new Flight(null, "AI104", "BLR", "DEL", LocalDate.now().plusDays(2), 12, 4800.0));
        };
    }
}
