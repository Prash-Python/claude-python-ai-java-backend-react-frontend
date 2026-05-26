"""BookingAgent calls the Java backend to actually reserve seats."""
from __future__ import annotations

import os
from typing import Any

import httpx

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8080")


class BookingAgent:
    name = "booking"

    async def book(self, slots: dict) -> dict[str, Any]:
        payload = {
            "source": slots["source"],
            "destination": slots["destination"],
            "travelDate": slots["travel_date"],
            "seats": slots["seats"],
            "passengerName": slots["passenger_name"],
        }
        async with httpx.AsyncClient(timeout=10) as client:
            try:
                resp = await client.post(f"{BACKEND_URL}/api/bookings", json=payload)
                resp.raise_for_status()
                return resp.json()
            except httpx.HTTPError as exc:
                return {
                    "success": False,
                    "message": f"Booking service error: {exc!s}",
                    "pnr": None,
                    "flightNumber": None,
                    "totalPrice": None,
                }
