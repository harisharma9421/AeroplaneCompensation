"""Local booking operations for real flight snapshots.

The platform does not call paid booking systems. Search returns real free API
flight data, then booking stores the chosen snapshot in the local repository.
"""

from __future__ import annotations

import secrets
import string
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from backend.repositories.booking_repository import get_booking, list_bookings, save_booking
from backend.services import flight_provider, india_market
from backend.validators.flight_input import validate_iata

router = APIRouter(prefix="/api/booking", tags=["booking"])

BOOKABLE_SOURCES = frozenset({"aviationstack", "opensky", "flightlabs", "aerodatabox"})
SEARCH_CACHE: dict[str, dict[str, Any]] = {}


class BookingRequest(BaseModel):
    flight_id: str
    passenger_name: str = Field(..., min_length=2)
    passenger_email: str
    passenger_class: str = "economy"
    refundable: bool = True
    flight: dict[str, Any] | None = None


class OperationRequest(BaseModel):
    pnr: str
    delay_minutes: int = Field(0, ge=0, le=1440)
    reason: str = "operational"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _pnr() -> str:
    alphabet = string.ascii_uppercase + string.digits
    while True:
        value = "".join(secrets.choice(alphabet) for _ in range(6))
        if not get_booking(value):
            return value


def _ticket_number() -> str:
    return f"IN{secrets.randbelow(900_000_000_000) + 100_000_000_000}"


@router.get("/search")
async def search_real_flights(
    from_iata: str = Query(..., alias="from", min_length=3, max_length=3),
    to_iata: str = Query(..., alias="to", min_length=3, max_length=3),
    date: str | None = None,
    max_flights: int = Query(8, ge=1, le=30),
) -> dict:
    origin = validate_iata(from_iata)
    destination = validate_iata(to_iata)
    if origin == destination:
        raise HTTPException(400, "origin and destination must differ")
    india_market.validate_india_route(origin, destination)
    if not date:
        date = datetime.now(timezone.utc).date().isoformat()
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError as exc:
        raise HTTPException(400, "date must use YYYY-MM-DD") from exc

    if not flight_provider.is_configured():
        raise HTTPException(503, "Add a free aviation API key before searching flights")
    provider, flights = await flight_provider.search_flights(origin, destination, date, max_flights)
    for flight in flights:
        SEARCH_CACHE[flight["id"]] = flight
    return {"provider": provider, "data": flights}


@router.post("/book")
def book_flight(request: BookingRequest) -> dict:
    flight = request.flight or SEARCH_CACHE.get(request.flight_id)
    if not flight:
        raise HTTPException(404, "flight snapshot not found; search again or pass the flight object")
    if flight.get("id") != request.flight_id:
        raise HTTPException(400, "flight_id does not match flight snapshot")
    if flight.get("source") not in BOOKABLE_SOURCES:
        raise HTTPException(400, "Flight must come from a configured free aviation provider")

    pnr = _pnr()
    ticket = {
        "pnr": pnr,
        "ticket_number": _ticket_number(),
        "booking_status": "confirmed",
        "booked_at": _utc_now_iso(),
        "passenger": {
            "name": request.passenger_name,
            "email": request.passenger_email,
            "class": request.passenger_class,
        },
        "refundable": request.refundable,
        "flight": {**flight, "status": "confirmed"},
        "source": flight.get("source"),
        "provider": flight.get("provider"),
        "operations": [],
    }
    return save_booking(pnr, ticket)


@router.get("/history")
def booking_history() -> dict:
    return {"data": list_bookings()}


@router.get("/ticket/{pnr}")
def get_ticket(pnr: str) -> dict:
    ticket = get_booking(pnr)
    if not ticket:
        raise HTTPException(404, "ticket not found")
    return ticket


@router.post("/simulate-delay")
def simulate_delay(request: OperationRequest) -> dict:
    ticket = get_booking(request.pnr)
    if not ticket:
        raise HTTPException(404, "ticket not found")
    ticket["flight"]["status"] = "delayed"
    ticket["flight"]["delay_minutes"] = request.delay_minutes
    ticket["flight"]["delay_reason"] = request.reason
    ticket["operations"].append({
        "type": "delay",
        "delay_minutes": request.delay_minutes,
        "reason": request.reason,
        "timestamp": _utc_now_iso(),
    })
    return ticket


@router.post("/simulate-cancellation")
def simulate_cancellation(request: OperationRequest) -> dict:
    ticket = get_booking(request.pnr)
    if not ticket:
        raise HTTPException(404, "ticket not found")
    ticket["flight"]["status"] = "cancelled"
    ticket["flight"]["delay_reason"] = request.reason
    ticket["operations"].append({
        "type": "cancellation",
        "reason": request.reason,
        "timestamp": _utc_now_iso(),
    })
    return ticket
