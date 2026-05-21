"""India-focused flight market: airports, routes, carriers, and fallback search."""

from __future__ import annotations

import json
import os
from functools import lru_cache
from typing import Any

from fastapi import HTTPException

_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
_INDIA_AIRPORTS_PATH = os.path.join(_DATA_DIR, "airports_india.json")

FLIGHT_MARKET = os.getenv("FLIGHT_MARKET", "IN").upper()
DEFAULT_CURRENCY = "INR"

# Great-circle-ish distances (km) for common India domestic & outbound routes
INDIA_ROUTES: dict[tuple[str, str], int] = {
    ("DEL", "BOM"): 1150, ("DEL", "BLR"): 1740, ("DEL", "MAA"): 1760,
    ("DEL", "HYD"): 1260, ("DEL", "CCU"): 1300, ("DEL", "AMD"): 780,
    ("DEL", "GOI"): 1510, ("DEL", "COK"): 2060, ("DEL", "PNQ"): 1180,
    ("DEL", "JAI"): 280, ("DEL", "LKO"): 420, ("DEL", "GAU"): 1450,
    ("DEL", "ATQ"): 410, ("DEL", "IXC"): 240, ("DEL", "VNS"): 680,
    ("DEL", "PAT"): 850, ("DEL", "SXR"): 510, ("DEL", "IXL"): 620,
    ("BOM", "BLR"): 840, ("BOM", "MAA"): 1030, ("BOM", "HYD"): 710,
    ("BOM", "CCU"): 1660, ("BOM", "AMD"): 440, ("BOM", "GOI"): 440,
    ("BOM", "COK"): 1050, ("BOM", "DEL"): 1150, ("BOM", "DXB"): 1930,
    ("BOM", "SIN"): 3900, ("BOM", "LHR"): 7050,
    ("BLR", "MAA"): 290, ("BLR", "HYD"): 520, ("BLR", "CCU"): 1560,
    ("BLR", "DEL"): 1740, ("BLR", "BOM"): 840, ("BLR", "GOI"): 490,
    ("BLR", "COK"): 360, ("BLR", "SIN"): 3180, ("BLR", "LHR"): 8050,
    ("MAA", "HYD"): 520, ("MAA", "BLR"): 290, ("MAA", "BOM"): 1030,
    ("MAA", "DEL"): 1760, ("MAA", "TRV"): 530, ("MAA", "COK"): 680,
    ("HYD", "BLR"): 520, ("HYD", "MAA"): 520, ("HYD", "BOM"): 710,
    ("HYD", "DEL"): 1260, ("HYD", "CCU"): 1180, ("HYD", "GOI"): 580,
    ("CCU", "BOM"): 1660, ("CCU", "DEL"): 1300, ("CCU", "GAU"): 250,
    ("AMD", "BOM"): 440, ("AMD", "DEL"): 780, ("GOI", "BOM"): 440,
    ("COK", "BLR"): 360, ("COK", "MAA"): 680, ("DEL", "DXB"): 2200,
    ("DEL", "SIN"): 4150, ("DEL", "LHR"): 6730, ("DEL", "BKK"): 2900,
    ("DEL", "KTM"): 800, ("DEL", "CMB"): 2380, ("DEL", "DAC"): 1220,
    ("BLR", "DXB"): 2700, ("MAA", "SIN"): 2900, ("HYD", "DXB"): 2800,
}


@lru_cache(maxsize=1)
def load_india_airports() -> list[dict[str, str]]:
    with open(_INDIA_AIRPORTS_PATH, encoding="utf-8") as handle:
        return json.load(handle)


@lru_cache(maxsize=1)
def indian_iata_codes() -> frozenset[str]:
    return frozenset(
        a["iata"]
        for a in load_india_airports()
        if a.get("country") == "India"
    )


def is_india_market() -> bool:
    return FLIGHT_MARKET == "IN"


def airport_by_iata(code: str) -> dict[str, str] | None:
    upper = code.upper()
    for row in load_india_airports():
        if row["iata"] == upper:
            return row
    return None


def validate_india_route(origin: str, destination: str) -> None:
    """India market: origin or destination must be an Indian airport."""
    if not is_india_market():
        return
    indian = indian_iata_codes()
    if origin not in indian and destination not in indian:
        raise HTTPException(
            status_code=400,
            detail="For India market, at least one airport must be in India "
            f"(e.g. DEL, BOM, BLR). Got {origin} → {destination}.",
        )


def search_airports_local(keyword: str, limit: int, india_only: bool = True) -> list[dict[str, str]]:
    keyword_upper = keyword.upper()
    terms = [t for t in keyword.lower().split() if t]
    results: list[dict[str, str]] = []
    seen: set[str] = set()

    for row in load_india_airports():
        if india_only and row.get("country") != "India":
            continue
        haystack = " ".join(
            (row["iata"], row["name"], row["city"], row["country"], row.get("region", ""))
        ).lower()
        match = keyword_upper == row["iata"] or keyword.lower() in haystack
        if not match and terms:
            match = all(term in haystack for term in terms)
        if match and row["iata"] not in seen:
            results.append({k: v for k, v in row.items() if k != "region"})
            seen.add(row["iata"])
        if len(results) >= limit:
            break

    if not india_only and len(results) < limit:
        for row in load_india_airports():
            if row.get("country") == "India":
                continue
            haystack = " ".join(
                (row["iata"], row["name"], row["city"], row["country"])
            ).lower()
            match = keyword_upper == row["iata"] or keyword.lower() in haystack
            if not match and terms:
                match = all(term in haystack for term in terms)
            if match and row["iata"] not in seen:
                results.append({k: v for k, v in row.items() if k != "region"})
                seen.add(row["iata"])
            if len(results) >= limit:
                break

    return results[:limit]


def filter_india_offers(flights: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Keep offers touching India; tag market metadata."""
    indian = indian_iata_codes()
    filtered = []
    for f in flights:
        dep = f.get("departure", {}).get("airport", "")
        arr = f.get("arrival", {}).get("airport", "")
        if dep not in indian and arr not in indian:
            continue
        f = {**f, "market": "IN", "domestic": dep in indian and arr in indian}
        if f.get("currency") != DEFAULT_CURRENCY:
            f["currency"] = f.get("currency") or DEFAULT_CURRENCY
        filtered.append(f)
    return filtered
