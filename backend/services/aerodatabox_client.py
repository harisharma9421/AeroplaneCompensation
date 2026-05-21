"""AeroDataBox RapidAPI free-tier client."""

from __future__ import annotations

import os
from datetime import datetime
from typing import Any

import httpx

from backend.services.india_market import DEFAULT_CURRENCY, INDIA_ROUTES, airport_by_iata

AERODATABOX_BASE = os.getenv("AERODATABOX_API_BASE", "https://aerodatabox.p.rapidapi.com")
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "") or os.getenv("AERODATABOX_RAPIDAPI_KEY", "")
RAPIDAPI_HOST = os.getenv("AERODATABOX_RAPIDAPI_HOST", "aerodatabox.p.rapidapi.com")


def is_configured() -> bool:
    return bool(RAPIDAPI_KEY.strip())


def _estimate_inr_price(origin: str, destination: str) -> int:
    distance = INDIA_ROUTES.get((origin, destination)) or INDIA_ROUTES.get((destination, origin)) or 1200
    return int(1200 + distance * 5.2)


def _duration(dep: str | None, arr: str | None) -> int:
    if not dep or not arr:
        return 0
    try:
        return max(0, int((datetime.fromisoformat(arr.replace("Z", "+00:00")) - datetime.fromisoformat(dep.replace("Z", "+00:00"))).total_seconds() // 60))
    except ValueError:
        return 0


def _parse(row: dict[str, Any], origin: str, destination: str, date: str) -> dict[str, Any] | None:
    movement = row.get("movement") or {}
    dep = movement.get("airport") or {}
    flight = row.get("number") or row.get("callSign") or ""
    airline = row.get("airline") or {}
    dep_time = (movement.get("scheduledTime") or {}).get("utc") or (movement.get("revisedTime") or {}).get("utc")
    arr_time = (row.get("arrival") or {}).get("scheduledTime", {}).get("utc")
    if not flight or not dep_time:
        return None
    origin_meta = airport_by_iata(origin) or {}
    dest_meta = airport_by_iata(destination) or {}
    code = str(flight)[:2]
    return {
        "id": f"aerodatabox-{flight}-{origin}-{destination}-{date}",
        "airlineCode": code,
        "airlineName": airline.get("name") or str(flight),
        "flightNumber": str(flight),
        "stops": 0,
        "departure": {"airport": origin, "airportName": dep.get("name") or origin_meta.get("name"), "time": dep_time},
        "arrival": {"airport": destination, "airportName": dest_meta.get("name"), "time": arr_time or dep_time},
        "durationMinutes": _duration(dep_time, arr_time),
        "price": _estimate_inr_price(origin, destination),
        "currency": DEFAULT_CURRENCY,
        "source": "aerodatabox",
        "provider": "aerodatabox",
        "status": (row.get("status") or "scheduled").lower(),
        "liveStatus": row.get("status"),
        "priceNote": "Estimated INR fare; AeroDataBox free tier provides schedule/status data",
    }


async def search_flights(origin: str, destination: str, date: str, max_flights: int = 10) -> list[dict[str, Any]]:
    if not is_configured():
        return []
    headers = {"X-RapidAPI-Key": RAPIDAPI_KEY, "X-RapidAPI-Host": RAPIDAPI_HOST}
    url = f"{AERODATABOX_BASE}/flights/airports/iata/{origin}/{date}T00:00/{date}T23:59"
    params = {"direction": "Departure", "withLeg": "true", "withCancelled": "true", "withCodeshared": "false"}
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
            payload = response.json()
    except httpx.HTTPError:
        return []

    rows = payload.get("departures") or []
    flights: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in rows:
        arr = ((row.get("arrival") or {}).get("airport") or {}).get("iata")
        if arr != destination:
            continue
        parsed = _parse(row, origin, destination, date)
        if not parsed or parsed["id"] in seen:
            continue
        seen.add(parsed["id"])
        flights.append(parsed)
        if len(flights) >= max_flights:
            break
    return flights
