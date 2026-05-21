from __future__ import annotations

from typing import Any

BOOKINGS: dict[str, dict[str, Any]] = {}


def save_booking(pnr: str, ticket: dict[str, Any]) -> dict[str, Any]:
    BOOKINGS[pnr] = ticket
    return ticket


def get_booking(pnr: str) -> dict[str, Any] | None:
    return BOOKINGS.get(pnr.upper())


def list_bookings() -> list[dict[str, Any]]:
    return sorted(BOOKINGS.values(), key=lambda b: b["booked_at"], reverse=True)
