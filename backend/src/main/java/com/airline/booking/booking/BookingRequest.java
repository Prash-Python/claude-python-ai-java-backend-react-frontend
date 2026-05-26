package com.airline.booking.booking;

import jakarta.validation.constraints.*;

import java.time.LocalDate;

public record BookingRequest(
        @NotBlank String source,
        @NotBlank String destination,
        @NotNull LocalDate travelDate,
        @Min(1) int seats,
        @NotBlank String passengerName
) {}
