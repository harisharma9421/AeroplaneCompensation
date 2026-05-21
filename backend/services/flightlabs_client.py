"""FlightLabs free-tier client.

FlightLabs mirrors AviationStack-style payloads for many endpoints, so the
normalizer reuses the AviationStack row parser where possible.
"""

from __future__ import annotations

import os
from typing import Any

import httpx
from fastapi import HTTPException

from backend.services.aviationstack_client import parse_flight_row

FLIGHTLABS_BASE = os.getenv("FLIGHTLABS_API_BASE", "https://app.goflightlabs.com")
ACCESS_KEY = os.getenv("FLIGHTLABS_ACCESS_KEY", "")


def is_configured() -> bool:
    return bool(ACCESS_KEY.strip())


async def search_flights(origin: str, destination: str, date: str, max_flights: int = 10) -> list[dict[str, Any]]:
    if not is_configured():
        return []
    params = {
        "access_key": ACCESS_KEY,
        "dep_iata": origin,
        "arr_iata": destination,
        "limit": min(100, max(max_flights * 4, 20)),
    }
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.get(f"{FLIGHTLABS_BASE}/flights", params=params)
            response.raise_for_status()
            payload = response.json()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(exc.response.status_code, f"FlightLabs API error: {exc.response.text}") from exc
    except httpx.HTTPError:
        return []

    rows = payload.get("data") if isinstance(payload, dict) else []
    flights: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in rows or []:
        parsed = parse_flight_row(row, origin, destination, (row.get("flight_date") or date)[:10])
        if not parsed or parsed["id"] in seen:
            continue
        parsed["source"] = "flightlabs"
        parsed["provider"] = "flightlabs"
        seen.add(parsed["id"])
        flights.append(parsed)
        if len(flights) >= max_flights:
            break
    return flights
