"""Aviationstack API — real-time Indian & global flight schedules (free tier)."""

from __future__ import annotations

import os
from datetime import datetime
from typing import Any

import httpx
from fastapi import HTTPException

from backend.services.india_market import DEFAULT_CURRENCY, INDIA_ROUTES, airport_by_iata

AVIATIONSTACK_BASE = os.getenv("AVIATIONSTACK_API_BASE", "http://api.aviationstack.com/v1")
ACCESS_KEY = os.getenv("AVIATIONSTACK_ACCESS_KEY", "")


def is_configured() -> bool:
    return bool(ACCESS_KEY.strip())


def _estimate_inr_price(origin: str, destination: str) -> int:
    distance = INDIA_ROUTES.get((origin, destination)) or INDIA_ROUTES.get((destination, origin))
    if not distance:
        distance = 1200
    return int(1200 + distance * 5.2)


def _duration_minutes(dep_time: str | None, arr_time: str | None) -> int:
    if not dep_time or not arr_time:
        return 0
    try:
        dep = datetime.fromisoformat(dep_time.replace("Z", "+00:00"))
        arr = datetime.fromisoformat(arr_time.replace("Z", "+00:00"))
        return max(0, int((arr - dep).total_seconds() // 60))
    except ValueError:
        return 0


def parse_flight_row(row: dict[str, Any], origin: str, destination: str, date: str) -> dict[str, Any] | None:
    airline = row.get("airline") or {}
    flight = row.get("flight") or {}
    dep = row.get("departure") or {}
    arr = row.get("arrival") or {}
    code = airline.get("iata") or (flight.get("iata") or "")[:2]
    if not code:
        return None

    number = flight.get("number") or (flight.get("iata") or "")[2:] or ""
    dep_iata = dep.get("iata") or origin
    arr_iata = arr.get("iata") or destination
    dep_time = dep.get("scheduled") or dep.get("estimated") or dep.get("actual")
    arr_time = arr.get("scheduled") or arr.get("estimated") or arr.get("actual")
    if not dep_time:
        return None

    origin_meta = airport_by_iata(dep_iata) or {}
    dest_meta = airport_by_iata(arr_iata) or {}
    duration = _duration_minutes(dep_time, arr_time) or 90

    flight_iata = flight.get("iata") or f"{code}{number}"
    unique_id = f"{flight_iata}-{dep_iata}-{arr_iata}-{date}-{row.get('flight_date', date)}"

    return {
        "id": unique_id,
        "airlineCode": code,
        "airlineName": airline.get("name") or code,
        "flightNumber": flight_iata if flight_iata else f"{code}{number}",
        "stops": 0,
        "departure": {
            "airport": dep_iata,
            "airportName": dep.get("airport") or origin_meta.get("name"),
            "terminal": dep.get("terminal"),
            "time": dep_time,
        },
        "arrival": {
            "airport": arr_iata,
            "airportName": arr.get("airport") or dest_meta.get("name"),
            "terminal": arr.get("terminal"),
            "time": arr_time or dep_time,
        },
        "durationMinutes": duration,
        "price": _estimate_inr_price(dep_iata, arr_iata),
        "currency": DEFAULT_CURRENCY,
        "source": "aviationstack",
        "status": row.get("flight_status") or "scheduled",
        "provider": "aviationstack",
        "liveStatus": row.get("flight_status"),
        "priceNote": "Estimated INR (Aviationstack free tier has no fares)",
    }


async def _get(path: str, params: dict[str, Any]) -> dict:
    if not is_configured():
        raise HTTPException(
            status_code=503,
            detail="Aviationstack not configured. Set AVIATIONSTACK_ACCESS_KEY in backend/.env",
        )
    query = {**params, "access_key": ACCESS_KEY}
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{AVIATIONSTACK_BASE}{path}",
                params=query,
                timeout=20.0,
            )
            response.raise_for_status()
            payload = response.json()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=exc.response.status_code,
            detail=f"Aviationstack API error: {exc.response.text}",
        ) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=503, detail=f"Aviationstack request failed: {exc}") from exc

    if payload.get("error"):
        err = payload["error"]
        msg = err.get("message") if isinstance(err, dict) else str(err)
        raise HTTPException(status_code=502, detail=f"Aviationstack: {msg}")
    return payload


async def search_flights(
    origin: str,
    destination: str,
    date: str,
    max_flights: int = 10,
) -> list[dict[str, Any]]:
    """
    Real-time flights for a route (Aviationstack free tier).

    Note: `flight_date` filtering requires a paid plan; we fetch live /flights
    and match `flight_date` in the response when possible.
    """
    payload = await _get(
        "/flights",
        {
            "dep_iata": origin,
            "arr_iata": destination,
            "limit": min(100, max(max_flights * 4, 20)),
        },
    )
    rows = payload.get("data") or []
    dated = [r for r in rows if (r.get("flight_date") or "")[:10] == date]
    pool = dated if dated else rows

    flights: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in pool:
        row_date = (row.get("flight_date") or date)[:10]
        parsed = parse_flight_row(row, origin, destination, row_date)
        if not parsed or parsed["id"] in seen:
            continue
        if not dated:
            parsed["priceNote"] = (
                "Live flights for today (free plan cannot query future dates by date)"
            )
        seen.add(parsed["id"])
        flights.append(parsed)
        if len(flights) >= max_flights:
            break
    return flights
