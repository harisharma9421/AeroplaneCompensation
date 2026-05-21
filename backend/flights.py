"""Free aviation flight search and local booking endpoints."""

from __future__ import annotations

import secrets
import string
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from backend.repositories.booking_repository import get_booking, list_bookings, save_booking
from backend.services import (
    aerodatabox_client,
    aviationstack_client,
    flight_provider,
    flightlabs_client,
    india_market,
    opensky_client,
)
from backend.validators.flight_input import validate_iata

router = APIRouter(prefix="/api/flights", tags=["flights"])

BOOKABLE_SOURCES = frozenset({"aviationstack", "opensky", "flightlabs", "aerodatabox"})


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _pnr() -> str:
    alphabet = string.ascii_uppercase + string.digits
    while True:
        value = "".join(secrets.choice(alphabet) for _ in range(6))
        if not get_booking(value):
            return value


@router.get("/status")
def flights_status() -> dict:
    provider = flight_provider.active_provider()
    return {
        "configured": provider is not None,
        "provider": provider,
        "providers": flight_provider.configured_providers(),
        "market": india_market.FLIGHT_MARKET,
        "currency": india_market.DEFAULT_CURRENCY,
        "aviationstack": aviationstack_client.is_configured(),
        "flightlabs": flightlabs_client.is_configured(),
        "aerodatabox": aerodatabox_client.is_configured(),
        "opensky": opensky_client.is_configured(),
        "indiaFallback": False,
        "hint": (
            "Using free aviation data providers. Booking is stored locally."
            if provider
            else "Add a free aviation API key in backend/.env. OpenSky works for supported live airport movements."
        ),
    }


@router.get("/airports")
async def search_airports(
    q: str = Query(..., min_length=2, max_length=64),
    limit: int = Query(12, ge=1, le=30),
    region: str = Query("in", pattern="^(in|all)$"),
) -> dict:
    keyword = q.strip()
    results = india_market.search_airports_local(keyword, limit, india_only=region == "in")
    return {"data": results[:limit], "market": india_market.FLIGHT_MARKET, "region": region}


@router.get("/search")
async def search_flights(
    from_iata: str = Query(..., alias="from", min_length=3, max_length=3),
    to_iata: str = Query(..., alias="to", min_length=3, max_length=3),
    date: str | None = None,
    max_flights: int = Query(10, ge=1, le=50),
) -> dict:
    try:
        origin = validate_iata(from_iata)
        destination = validate_iata(to_iata)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if origin == destination:
        raise HTTPException(status_code=400, detail="Origin and destination must differ")
    india_market.validate_india_route(origin, destination)

    if not date:
        date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    else:
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="Date must be in YYYY-MM-DD format") from exc

    if not flight_provider.is_configured():
        raise HTTPException(
            status_code=503,
            detail="Flight search unavailable. Add AVIATIONSTACK_ACCESS_KEY, FLIGHTLABS_ACCESS_KEY, or RAPIDAPI_KEY in backend/.env.",
        )

    try:
        provider_name, flights = await flight_provider.search_flights(origin, destination, date, max_flights)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Flight search failed: {exc}") from exc

    return {
        "meta": {
            "origin": origin,
            "destination": destination,
            "date": date,
            "count": len(flights),
            "provider": provider_name,
            "market": india_market.FLIGHT_MARKET,
            "currency": india_market.DEFAULT_CURRENCY,
        },
        "data": flights,
    }


class LiveBookingRequest(BaseModel):
    flight_id: str
    passenger_name: str = Field(..., min_length=2)
    passenger_email: str
    passenger_class: str = "economy"
    refundable: bool = True
    flight: dict[str, Any]


@router.post("/book")
def book_live_flight(request: LiveBookingRequest) -> dict:
    flight = request.flight
    if flight.get("id") != request.flight_id:
        raise HTTPException(status_code=400, detail="flight_id does not match flight snapshot")
    if flight.get("source") not in BOOKABLE_SOURCES:
        raise HTTPException(status_code=400, detail="Flight must come from a configured free aviation provider")
    required = ("departure", "arrival", "airlineName", "flightNumber")
    if not all(flight.get(key) for key in required):
        raise HTTPException(status_code=400, detail="Incomplete flight snapshot")

    pnr = _pnr()
    ticket = {
        "pnr": pnr,
        "ticket_number": f"IN{secrets.randbelow(900_000_000_000) + 100_000_000_000}",
        "booking_status": "confirmed",
        "booked_at": _utc_now_iso(),
        "passenger": {
            "name": request.passenger_name,
            "email": request.passenger_email,
            "class": request.passenger_class,
        },
        "refundable": request.refundable,
        "flight": {**flight, "status": "confirmed"},
        "operations": [],
        "source": flight.get("source"),
        "provider": flight.get("provider"),
    }
    return save_booking(pnr, ticket)


@router.get("/history")
def flight_booking_history() -> dict:
    return {
        "data": [
            b
            for b in list_bookings()
            if b.get("source") in BOOKABLE_SOURCES
            or b.get("flight", {}).get("source") in BOOKABLE_SOURCES
        ]
    }
