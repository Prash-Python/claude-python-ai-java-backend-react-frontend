package com.airline.booking.booking;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.Instant;

@Entity
@Table(name = "bookings")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Booking {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String pnr;

    @Column(nullable = false)
    private Long flightId;

    @Column(nullable = false)
    private String passengerName;

    @Column(nullable = false)
    private int seats;

    @Column(nullable = false)
    private Instant createdAt;
}
