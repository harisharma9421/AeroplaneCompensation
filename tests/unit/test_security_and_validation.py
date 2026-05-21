from __future__ import annotations

import pytest

from backend.security import create_access_token, decode_token, hash_password, verify_password
from backend.validators.flight_input import validate_iata


def test_password_hashing_and_verification():
    hashed = hash_password("StrongPass123")
    assert hashed != "StrongPass123"
    assert verify_password("StrongPass123", hashed)
    assert not verify_password("wrong", hashed)


def test_jwt_roundtrip_contains_subject():
    token = create_access_token({"sub": "42"})
    payload = decode_token(token)
    assert payload["sub"] == "42"


def test_iata_validator_rejects_invalid_values():
    assert validate_iata("del") == "DEL"
    with pytest.raises(ValueError):
        validate_iata("D1L")
