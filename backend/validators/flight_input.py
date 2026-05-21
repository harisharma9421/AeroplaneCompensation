from __future__ import annotations


def validate_iata(code: str) -> str:
    value = (code or "").upper().strip()
    if len(value) != 3 or not value.isalpha():
        raise ValueError("IATA code must be exactly 3 letters")
    return value
