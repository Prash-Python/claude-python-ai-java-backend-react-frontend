package com.airline.booking.booking;

public record BookingResponse(
        boolean success,
        String message,
        String pnr,
        String flightNumber,
        Double totalPrice
) {
    public static BookingResponse failure(String message) {
        return new BookingResponse(false, message, null, null, null);
    }
}
