"""Generate a realistic synthetic DGCA-style compensation dataset.

The labels intentionally come from a noisy stochastic process. DGCA-related
factors influence the probability and amount, but there is no deterministic
serving rule that the API later applies.
"""

from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from models.preprocessing import (
    AIRLINE_DELAY_INDEX,
    AIRPORT_CONGESTION,
    REASON_CANCEL_RISK,
    WEATHER_SEVERITY,
)

RNG = np.random.default_rng(seed=42)

AIRLINES = [
    "IndiGo", "Air India", "SpiceJet", "Vistara",
    "Akasa Air", "Air India Express", "Star Air",
]
AIRLINE_SETTLEMENT_RATE = {
    "IndiGo": 0.78,
    "Air India": 0.62,
    "SpiceJet": 0.55,
    "Vistara": 0.88,
    "Akasa Air": 0.82,
    "Air India Express": 0.66,
    "Star Air": 0.58,
}
AIRPORTS = [
    "DEL", "BOM", "BLR", "HYD", "MAA", "CCU", "AMD", "COK",
    "PNQ", "GOI", "JAI", "LKO", "IXC", "PAT", "GAU", "TRV",
    "BBI", "IXR", "VTZ", "IXM", "SXR", "DXB", "SIN", "LHR", "BKK",
]
REASONS = ["technical", "weather", "crew", "atc", "security", "operational", "airline_staffing"]
REASON_WEIGHTS = [0.28, 0.20, 0.11, 0.18, 0.04, 0.14, 0.05]
AIRLINE_FAULT = {
    "technical": 1.0,
    "weather": 0.08,
    "crew": 0.9,
    "atc": 0.12,
    "security": 0.05,
    "operational": 0.78,
    "airline_staffing": 0.92,
}
WEATHER = ["clear", "rain", "fog", "storm", "wind"]
TIME_OF_DAY = ["morning", "afternoon", "evening", "night"]
PAX_TYPES = ["economy", "premium_economy", "business", "first"]
REFUND = ["not_requested", "requested", "processed", "denied"]


def _base_fare(distance_km: np.ndarray, international: np.ndarray) -> np.ndarray:
    fare = distance_km * np.where(international, 7.8, 5.0) + RNG.normal(900, 500, size=len(distance_km))
    return np.clip(fare, 1800, 90000)


def generate(n_rows: int = 60_000) -> pd.DataFrame:
    n = n_rows
    airline = RNG.choice(AIRLINES, size=n)
    domestic_international = np.where(RNG.random(n) < 0.86, "domestic", "international")
    is_international = domestic_international == "international"

    src = RNG.choice(AIRPORTS[:21], size=n)
    dst_pool = np.array(AIRPORTS)
    dst = RNG.choice(dst_pool, size=n)
    collisions = dst == src
    while collisions.any():
        dst[collisions] = RNG.choice(dst_pool, size=collisions.sum())
        collisions = dst == src

    distance_domestic = np.where(RNG.random(n) < 0.58, RNG.normal(720, 220, n), RNG.normal(1750, 420, n))
    distance_international = RNG.normal(3600, 1500, n)
    distance_km = np.where(is_international, distance_international, distance_domestic)
    distance_km = np.clip(distance_km, 150, 9000).round(0).astype(int)

    reason = RNG.choice(REASONS, size=n, p=REASON_WEIGHTS)
    weather_condition = RNG.choice(WEATHER, size=n, p=[0.55, 0.18, 0.11, 0.08, 0.08])
    flight_time = RNG.choice(TIME_OF_DAY, size=n, p=[0.30, 0.25, 0.25, 0.20])
    day_of_week = RNG.integers(0, 7, size=n)
    passenger_type = RNG.choice(PAX_TYPES, size=n, p=[0.77, 0.12, 0.09, 0.02])

    u = RNG.random(n)
    departure_delay = np.where(
        u < 0.62, RNG.integers(0, 60, n),
        np.where(u < 0.84, RNG.integers(60, 180, n),
                 np.where(u < 0.95, RNG.integers(180, 360, n), RNG.integers(360, 900, n))),
    ).astype(int)
    arrival_delay = np.maximum(0, departure_delay + RNG.normal(0, 28, n).round().astype(int))

    cancellation = (RNG.random(n) < np.where(reason == "weather", 0.07, 0.035)).astype(int)
    departure_delay[cancellation == 1] = 0
    arrival_delay[cancellation == 1] = 0
    delay_minutes = np.maximum(departure_delay, arrival_delay)
    cancellation_notice_hours = np.where(
        cancellation == 1,
        RNG.choice([0, 6, 24, 48, 168, 336, 504], size=n, p=[0.22, 0.14, 0.20, 0.18, 0.12, 0.10, 0.04]),
        -1,
    )

    overbooking = (RNG.random(n) < 0.025).astype(int)
    denied_boarding = (overbooking & (RNG.random(n) < 0.42)).astype(int)
    alt_offer = np.where(cancellation | denied_boarding | (delay_minutes >= 360), RNG.random(n) < 0.58, RNG.random(n) < 0.08).astype(int)
    refund_status = RNG.choice(REFUND, size=n, p=[0.68, 0.16, 0.11, 0.05])

    pax_mult = np.array([{"economy": 1.0, "premium_economy": 1.7, "business": 3.2, "first": 5.5}[p] for p in passenger_type])
    ticket_price = (_base_fare(distance_km, is_international) * pax_mult).round(0).astype(int)
    airline_delay_index = np.array([AIRLINE_DELAY_INDEX.get(a, 0.5) for a in airline])
    airport_congestion_score = np.maximum(
        np.array([AIRPORT_CONGESTION.get(a, 0.42) for a in src]),
        np.array([AIRPORT_CONGESTION.get(a, 0.42) for a in dst]),
    )
    seasonal_risk_factor = np.where(np.isin(day_of_week, [4, 5, 6]), 0.78, 0.42)
    weather_severity_score = np.array([WEATHER_SEVERITY.get(w, 0.25) for w in weather_condition])
    historical_route_risk = np.minimum(0.95, 0.25 + distance_km / 9000 + airport_congestion_score * 0.25)
    peak_hour_risk = np.where(np.isin(flight_time, ["morning", "evening"]), 0.72, 0.38)
    holiday_travel_factor = np.where(np.isin(day_of_week, [5, 6]), 0.7, 0.3)
    cancellation_probability_index = np.minimum(
        0.95,
        np.array([REASON_CANCEL_RISK.get(r, 0.35) for r in reason]) * 0.45
        + weather_severity_score * 0.25
        + airport_congestion_score * 0.15
        + np.minimum(delay_minutes / 900, 1.0) * 0.15,
    )

    settlement = np.array([AIRLINE_SETTLEMENT_RATE[a] for a in airline])
    fault = np.array([AIRLINE_FAULT[r] for r in reason])
    fault = np.where(np.isin(weather_condition, ["storm", "fog"]) & (reason == "weather"), fault * 0.55, fault)
    delay_score = np.minimum(delay_minutes / 360.0, 1.0)
    cancel_score = cancellation * np.where(cancellation_notice_hours <= 336, 0.85, 0.25)
    denied_score = denied_boarding * 0.95
    alt_penalty = alt_offer * 0.14
    refund_penalty = np.isin(refund_status, ["processed"]).astype(float) * 0.18
    class_uplift = np.array([{"economy": 0.0, "premium_economy": 0.03, "business": 0.08, "first": 0.11}[p] for p in passenger_type])

    latent = (
        -1.12
        + 2.05 * delay_score
        + 1.85 * cancel_score
        + 2.20 * denied_score
        + 1.18 * fault
        + 0.35 * airline_delay_index
        + 0.25 * historical_route_risk
        + 0.18 * peak_hour_risk
        + 0.65 * settlement
        + 0.24 * is_international.astype(float)
        + class_uplift
        - alt_penalty
        - refund_penalty
        + RNG.normal(0, 0.55, n)
    )
    p_eligible = 1.0 / (1.0 + np.exp(-latent))
    eligibility = (RNG.random(n) < p_eligible).astype(int)

    distance_band = np.select([distance_km <= 1000, distance_km <= 2000], [4300, 6500], default=8500)
    delay_amount = np.select(
        [delay_minutes >= 360, delay_minutes >= 240, delay_minutes >= 180, delay_minutes >= 120, delay_minutes >= 60],
        [7800, 6100, 4700, 3000, 1200],
        default=300,
    )
    amount = (
        0.48 * delay_amount
        + 0.52 * distance_band * (cancellation | denied_boarding | (delay_minutes >= 180))
        + 0.030 * ticket_price
        + 2200 * denied_boarding
        + 1300 * (cancellation & (cancellation_notice_hours <= 24))
    )
    amount *= 0.62 + 0.55 * settlement
    amount *= 0.72 + 0.50 * fault
    amount *= 1.0 + 0.04 * is_international.astype(float) + class_uplift
    amount *= np.where(alt_offer, 0.86, 1.0)
    amount += RNG.normal(0, 650, n)
    amount = np.clip(amount, 0, 18000)
    amount = np.where(eligibility == 1, amount, 0).round(0).astype(int)
    compensation_range = np.select(
        [amount == 0, amount <= 2500, amount <= 7500],
        ["none", "low", "medium"],
        default="high",
    )

    return pd.DataFrame({
        "airline": airline,
        "source_airport": src,
        "destination_airport": dst,
        "distance_km": distance_km,
        "delay_minutes": delay_minutes,
        "departure_delay_minutes": departure_delay,
        "arrival_delay_minutes": arrival_delay,
        "cancellation": cancellation,
        "cancellation_notice_hours": cancellation_notice_hours,
        "overbooking": overbooking,
        "denied_boarding": denied_boarding,
        "delay_reason": reason,
        "ticket_price": ticket_price,
        "flight_time": flight_time,
        "day_of_week": day_of_week,
        "passenger_type": passenger_type,
        "domestic_international": domestic_international,
        "weather_condition": weather_condition,
        "refund_status": refund_status,
        "alternative_flight_offered": alt_offer,
        "airline_delay_index": airline_delay_index.round(4),
        "airport_congestion_score": airport_congestion_score.round(4),
        "seasonal_risk_factor": seasonal_risk_factor.round(4),
        "weather_severity_score": weather_severity_score.round(4),
        "historical_route_risk": historical_route_risk.round(4),
        "peak_hour_risk": peak_hour_risk.round(4),
        "holiday_travel_factor": holiday_travel_factor.round(4),
        "cancellation_probability_index": cancellation_probability_index.round(4),
        "compensation_eligibility": eligibility,
        "compensation_range_category": compensation_range,
        "compensation_amount": amount,
    })


def main() -> None:
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataset.csv")
    df = generate(60_000)
    df.to_csv(out_path, index=False)
    print(f"wrote {out_path} rows={len(df):,}")
    print(df["compensation_eligibility"].value_counts(normalize=True).round(3))
    print(df.loc[df.compensation_eligibility == 1, "compensation_amount"].describe().round(1))


if __name__ == "__main__":
    main()
