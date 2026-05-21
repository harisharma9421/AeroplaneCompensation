"""Free aviation API provider fanout.

Search uses only free or free-tier-compatible aviation data providers. Booking
is deliberately local: users book a real flight snapshot returned by these
providers, then the app stores that simulated booking in the local repository.
"""

from __future__ import annotations

import os
from typing import Any

from backend.services import (
    aerodatabox_client,
    aviationstack_client,
    flightlabs_client,
    india_market,
    opensky_client,
)

PROVIDER = os.getenv("FLIGHT_PROVIDER", "auto").lower()
FREE_PROVIDER_ORDER = ("aviationstack", "flightlabs", "aerodatabox", "opensky")


def _provider_configured(name: str) -> bool:
    return {
        "aviationstack": aviationstack_client.is_configured(),
        "flightlabs": flightlabs_client.is_configured(),
        "aerodatabox": aerodatabox_client.is_configured(),
        "opensky": opensky_client.is_configured(),
    }.get(name, False)


def active_provider() -> str | None:
    if PROVIDER in FREE_PROVIDER_ORDER:
        return PROVIDER if _provider_configured(PROVIDER) else None
    configured = configured_providers()
    return configured[0] if configured else None


def configured_providers() -> list[str]:
    return [name for name in FREE_PROVIDER_ORDER if _provider_configured(name)]


def is_configured() -> bool:
    return bool(configured_providers())


def _apply_india_market(flights: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not india_market.is_india_market():
        return flights
    return india_market.filter_india_offers(flights)


async def _search_one(provider: str, origin: str, destination: str, date: str, max_flights: int) -> list[dict[str, Any]]:
    if provider == "aviationstack":
        return await aviationstack_client.search_flights(origin, destination, date, max_flights)
    if provider == "flightlabs":
        return await flightlabs_client.search_flights(origin, destination, date, max_flights)
    if provider == "aerodatabox":
        return await aerodatabox_client.search_flights(origin, destination, date, max_flights)
    if provider == "opensky":
        return await opensky_client.search_flights(origin, destination, date, max_flights)
    return []


async def search_flights(
    origin: str,
    destination: str,
    date: str,
    max_flights: int,
) -> tuple[str, list[dict[str, Any]]]:
    providers = [PROVIDER] if PROVIDER in FREE_PROVIDER_ORDER else configured_providers()
    providers = [p for p in providers if _provider_configured(p)]
    if not providers:
        raise RuntimeError(
            "No free aviation provider configured. Add AVIATIONSTACK_ACCESS_KEY, "
            "FLIGHTLABS_ACCESS_KEY, RAPIDAPI_KEY for AeroDataBox, or use OpenSky-supported airports."
        )

    errors: list[str] = []
    for provider in providers:
        try:
            flights = _apply_india_market(
                await _search_one(provider, origin, destination, date, max_flights)
            )
        except Exception as exc:
            errors.append(f"{provider}: {exc}")
            continue
        if flights:
            return provider, flights[:max_flights]

    provider_label = "+".join(providers)
    if errors:
        provider_label = f"{provider_label} ({'; '.join(errors[:2])})"
    return provider_label, []
