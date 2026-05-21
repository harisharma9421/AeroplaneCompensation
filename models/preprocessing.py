"""Shared feature contract for training and inference.

The serialized sklearn pipelines own encoding and scaling. This module keeps
the raw feature list stable so dataset generation, training, and serving agree
on column names and defaults.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

TARGET_CLS = "compensation_eligibility"
TARGET_CAT = "compensation_range_category"
TARGET_REG = "compensation_amount"

NUMERIC_COLS = [
    "delay_minutes",
    "departure_delay_minutes",
    "arrival_delay_minutes",
    "cancellation",
    "cancellation_notice_hours",
    "overbooking",
    "denied_boarding",
    "distance_km",
    "ticket_price",
    "day_of_week",
    "alternative_flight_offered",
    "airline_delay_index",
    "airport_congestion_score",
    "seasonal_risk_factor",
    "weather_severity_score",
    "historical_route_risk",
    "peak_hour_risk",
    "holiday_travel_factor",
    "cancellation_probability_index",
]

CATEGORICAL_COLS = [
    "airline",
    "source_airport",
    "destination_airport",
    "delay_reason",
    "flight_time",
    "passenger_type",
    "domestic_international",
    "weather_condition",
    "refund_status",
]

FEATURE_COLS = NUMERIC_COLS + CATEGORICAL_COLS

DEFAULTS: dict[str, Any] = {
    "airline": "unknown",
    "source_airport": "unknown",
    "destination_airport": "unknown",
    "distance_km": 0.0,
    "delay_minutes": 0,
    "departure_delay_minutes": 0,
    "arrival_delay_minutes": 0,
    "cancellation": 0,
    "cancellation_notice_hours": -1,
    "overbooking": 0,
    "denied_boarding": 0,
    "delay_reason": "unknown",
    "ticket_price": 0.0,
    "flight_time": "unknown",
    "day_of_week": 0,
    "passenger_type": "economy",
    "domestic_international": "domestic",
    "weather_condition": "clear",
    "refund_status": "not_requested",
    "alternative_flight_offered": 0,
    "airline_delay_index": None,
    "airport_congestion_score": None,
    "seasonal_risk_factor": None,
    "weather_severity_score": None,
    "historical_route_risk": None,
    "peak_hour_risk": None,
    "holiday_travel_factor": None,
    "cancellation_probability_index": None,
}

AIRLINE_DELAY_INDEX = {
    "IndiGo": 0.38,
    "Air India": 0.55,
    "SpiceJet": 0.64,
    "Vistara": 0.31,
    "Akasa Air": 0.36,
    "Air India Express": 0.58,
    "Star Air": 0.62,
}
AIRPORT_CONGESTION = {
    "DEL": 0.88,
    "BOM": 0.92,
    "BLR": 0.81,
    "HYD": 0.63,
    "MAA": 0.61,
    "CCU": 0.58,
    "DXB": 0.76,
    "SIN": 0.72,
    "LHR": 0.9,
}
WEATHER_SEVERITY = {"clear": 0.05, "rain": 0.35, "fog": 0.65, "storm": 0.9, "wind": 0.5}
REASON_CANCEL_RISK = {
    "technical": 0.46,
    "weather": 0.58,
    "crew": 0.38,
    "atc": 0.35,
    "security": 0.28,
    "operational": 0.42,
    "airline_staffing": 0.48,
}


def normalize_record(record: dict[str, Any]) -> dict[str, Any]:
    """Return a complete raw-feature record with consistent scalar types."""
    out = dict(DEFAULTS)
    out.update({k: v for k, v in record.items() if v is not None})

    if "departure_delay_minutes" not in record or record.get("departure_delay_minutes") is None:
        out["departure_delay_minutes"] = out["delay_minutes"]
    if "arrival_delay_minutes" not in record or record.get("arrival_delay_minutes") is None:
        out["arrival_delay_minutes"] = out["delay_minutes"]

    origin = str(out["source_airport"]).upper()
    destination = str(out["destination_airport"]).upper()
    airline = str(out["airline"])
    weather = str(out["weather_condition"]).lower()
    reason = str(out["delay_reason"]).lower()
    flight_time = str(out["flight_time"]).lower()
    distance = float(out["distance_km"] or 0)
    delay = float(out["delay_minutes"] or 0)

    out["airline_delay_index"] = out["airline_delay_index"] if out["airline_delay_index"] is not None else AIRLINE_DELAY_INDEX.get(airline, 0.5)
    out["airport_congestion_score"] = out["airport_congestion_score"] if out["airport_congestion_score"] is not None else max(AIRPORT_CONGESTION.get(origin, 0.42), AIRPORT_CONGESTION.get(destination, 0.42))
    out["seasonal_risk_factor"] = out["seasonal_risk_factor"] if out["seasonal_risk_factor"] is not None else (0.78 if int(float(out["day_of_week"])) in (4, 5, 6) else 0.42)
    out["weather_severity_score"] = out["weather_severity_score"] if out["weather_severity_score"] is not None else WEATHER_SEVERITY.get(weather, 0.25)
    out["historical_route_risk"] = out["historical_route_risk"] if out["historical_route_risk"] is not None else min(0.95, 0.25 + distance / 9000 + out["airport_congestion_score"] * 0.25)
    out["peak_hour_risk"] = out["peak_hour_risk"] if out["peak_hour_risk"] is not None else (0.72 if flight_time in {"morning", "evening"} else 0.38)
    out["holiday_travel_factor"] = out["holiday_travel_factor"] if out["holiday_travel_factor"] is not None else (0.7 if int(float(out["day_of_week"])) in (5, 6) else 0.3)
    out["cancellation_probability_index"] = out["cancellation_probability_index"] if out["cancellation_probability_index"] is not None else min(
        0.95,
        REASON_CANCEL_RISK.get(reason, 0.35) * 0.45
        + out["weather_severity_score"] * 0.25
        + out["airport_congestion_score"] * 0.15
        + min(delay / 900, 1.0) * 0.15,
    )

    for col in NUMERIC_COLS:
        out[col] = float(out[col])
    for col in CATEGORICAL_COLS:
        out[col] = str(out[col]).strip()
    return {col: out[col] for col in FEATURE_COLS}


def frame_from_records(records: list[dict[str, Any]]) -> pd.DataFrame:
    rows = [normalize_record(r) for r in records]
    return pd.DataFrame(rows, columns=FEATURE_COLS)
