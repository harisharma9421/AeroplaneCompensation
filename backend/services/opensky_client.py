"""OpenSky Network client for free live/historical flight movement data."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import httpx

from backend.services.india_market import DEFAULT_CURRENCY, INDIA_ROUTES, airport_by_iata

OPENSKY_BASE = "https://opensky-network.org/api"

IATA_TO_ICAO = {
    "DEL": "VIDP",
    "BOM": "VABB",
    "BLR": "VOBL",
    "MAA": "VOMM",
    "HYD": "VOHS",
    "CCU": "VECC",
    "AMD": "VAAH",
    "GOI": "VOGO",
    "COK": "VOCI",
    "PNQ": "VAPO",
    "JAI": "VIJP",
    "LKO": "VILK",
    "IXC": "VICG",
    "GAU": "VEGT",
    "TRV": "VOTV",
    "DXB": "OMDB",
    "SIN": "WSSS",
    "LHR": "EGLL",
    "BKK": "VTBS",
    "KTM": "VNKT",
    "CMB": "VCBI",
}
ICAO_TO_IATA = {value: key for key, value in IATA_TO_ICAO.items()}


def is_configured() -> bool:
    return True


def _estimate_inr_price(origin: str, destination: str) -> int:
    distance = INDIA_ROUTES.get((origin, destination)) or INDIA_ROUTES.get((destination, origin)) or 1200
    return int(1200 + distance * 5.2)


def _iso(ts: int | None) -> str | None:
    if not ts:
        return None
    return datetime.fromtimestamp(ts, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _duration_minutes(start: int | None, end: int | None) -> int:
    if not start or not end:
        return 0
    return max(0, int((end - start) // 60))


def _parse(row: dict[str, Any], origin: str, destination: str, date: str) -> dict[str, Any] | None:
    callsign = str(row.get("callsign") or "").strip()
    if not callsign:
        return None
    dep_icao = row.get("estDepartureAirport")
    arr_icao = row.get("estArrivalAirport")
    dep_iata = ICAO_TO_IATA.get(dep_icao, origin)
    arr_iata = ICAO_TO_IATA.get(arr_icao, destination)
    if dep_iata != origin or arr_iata != destination:
        return None

    dep_time = _iso(row.get("firstSeen"))
    arr_time = _iso(row.get("lastSeen"))
    if not dep_time:
        return None
    airline_code = callsign[:2] if callsign[:2].isalpha() else callsign[:3]
    origin_meta = airport_by_iata(origin) or {}
    dest_meta = airport_by_iata(destination) or {}

    return {
        "id": f"opensky-{row.get('icao24')}-{callsign}-{date}",
        "airlineCode": airline_code,
        "airlineName": callsign,
        "flightNumber": callsign,
        "stops": 0,
        "departure": {
            "airport": origin,
            "airportName": origin_meta.get("name"),
            "time": dep_time,
        },
        "arrival": {
            "airport": destination,
            "airportName": dest_meta.get("name"),
            "time": arr_time or dep_time,
        },
        "durationMinutes": _duration_minutes(row.get("firstSeen"), row.get("lastSeen")),
        "price": _estimate_inr_price(origin, destination),
        "currency": DEFAULT_CURRENCY,
        "source": "opensky",
        "provider": "opensky",
        "status": "landed" if arr_time else "active",
        "liveStatus": "OpenSky movement record",
        "priceNote": "Estimated INR fare; OpenSky provides flight movement data only",
    }


async def search_flights(origin: str, destination: str, date: str, max_flights: int = 10) -> list[dict[str, Any]]:
    origin_icao = IATA_TO_ICAO.get(origin)
    if not origin_icao:
        return []

    try:
        requested = datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        requested = datetime.now(timezone.utc)
    now = datetime.now(timezone.utc)
    end_dt = min(requested.replace(hour=23, minute=59, second=59), now)
    begin_dt = end_dt.replace(hour=0, minute=0, second=0)
    if begin_dt >= end_dt:
        begin_dt = now.replace(hour=0, minute=0, second=0)
        end_dt = now

    params = {"airport": origin_icao, "begin": int(begin_dt.timestamp()), "end": int(end_dt.timestamp())}
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.get(f"{OPENSKY_BASE}/flights/departure", params=params)
            response.raise_for_status()
            rows = response.json() or []
    except httpx.HTTPError:
        return []

    flights: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in rows:
        parsed = _parse(row, origin, destination, date)
        if not parsed or parsed["id"] in seen:
            continue
        seen.add(parsed["id"])
        flights.append(parsed)
        if len(flights) >= max_flights:
            break
    return flights
