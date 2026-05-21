"""Pydantic request / response schemas for the API."""

from __future__ import annotations

from typing import Any
from pydantic import BaseModel, Field, field_validator


class FlightInput(BaseModel):
    airline: str = Field(..., examples=["IndiGo"])
    source_airport: str = Field(..., examples=["DEL"])
    destination_airport: str = Field(..., examples=["BLR"])
    distance_km: float = Field(..., ge=0, examples=[1740])
    delay_minutes: int = Field(..., ge=0, examples=[240])
    cancellation: int = Field(0, ge=0, le=1)
    cancellation_notice_hours: int = Field(
        -1, description="-1 if not a cancellation; hours of notice otherwise",
    )
    delay_reason: str = Field(..., examples=["technical"])
    ticket_price: float = Field(..., ge=0, examples=[6500])
    flight_time: str = Field("morning", examples=["morning"])
    day_of_week: int = Field(0, ge=0, le=6)
    passenger_type: str = Field("economy", examples=["economy"])
    overbooking: int = Field(0, ge=0, le=1)
    denied_boarding: int = Field(0, ge=0, le=1)
    domestic_international: str = Field("domestic", examples=["domestic"])
    departure_delay_minutes: int | None = Field(None, ge=0)
    arrival_delay_minutes: int | None = Field(None, ge=0)
    weather_condition: str = Field("clear", examples=["clear"])
    refund_status: str = Field("not_requested", examples=["not_requested"])
    alternative_flight_offered: int = Field(0, ge=0, le=1)

    @field_validator(
        "delay_reason",
        "flight_time",
        "passenger_type",
        "airline",
        "domestic_international",
        "weather_condition",
        "refund_status",
    )
    @classmethod
    def _lower(cls, v: str) -> str:
        return v.strip()

    def to_record(self) -> dict[str, Any]:
        record = self.model_dump()
        if record["departure_delay_minutes"] is None:
            record["departure_delay_minutes"] = record["delay_minutes"]
        if record["arrival_delay_minutes"] is None:
            record["arrival_delay_minutes"] = record["delay_minutes"]
        return record


class PredictionResponse(BaseModel):
    eligibility: bool
    eligibility_probability: float
    compensation_amount_inr: int
    compensation_range_category: str
    raw_model_amount_inr: float
    confidence: float
    top_factors: list[str]
    feature_contributions: list[dict[str, float | str]]
    model_used: str
    model_type: str
    prediction_trace_id: str
    feature_vector: dict[str, Any]
    prediction_probabilities: dict[str, float]
    rule_adjustments: list[str] = []
    entitlements: list[str]
    dgca_clause: str
    disclaimer: str
    reasoning: str


class ExplainRequest(FlightInput):
    question: str | None = Field(
        None,
        description="Optional user question, e.g. 'Why did I not get compensation?'",
    )


class ExplainResponse(PredictionResponse):
    explanation: str
    question: str | None = None


class ChatRequest(BaseModel):
    """Chat turn — question required; flight fields optional for ML-grounded answers."""

    question: str = Field(..., min_length=1, max_length=4000)

    airline: str | None = None
    source_airport: str | None = None
    destination_airport: str | None = None
    distance_km: float | None = None
    delay_minutes: int | None = None
    cancellation: int | None = None
    cancellation_notice_hours: int | None = None
    delay_reason: str | None = None
    ticket_price: float | None = None
    flight_time: str | None = None
    day_of_week: int | None = None
    passenger_type: str | None = None
    overbooking: int | None = None
    denied_boarding: int | None = None
    domestic_international: str | None = None
    departure_delay_minutes: int | None = None
    arrival_delay_minutes: int | None = None
    weather_condition: str | None = None
    refund_status: str | None = None
    alternative_flight_offered: int | None = None

    def has_flight_context(self) -> bool:
        return bool(
            self.airline
            and self.source_airport
            and self.destination_airport
            and self.delay_minutes is not None
            and self.delay_reason
            and self.ticket_price is not None
            and self.distance_km is not None
        )

    def to_flight_record(self) -> dict[str, Any]:
        delay = int(self.delay_minutes or 0)
        return {
            "airline": (self.airline or "IndiGo").strip(),
            "source_airport": (self.source_airport or "DEL").strip().upper(),
            "destination_airport": (self.destination_airport or "BOM").strip().upper(),
            "distance_km": float(self.distance_km or 1150),
            "delay_minutes": delay,
            "cancellation": int(self.cancellation or 0),
            "cancellation_notice_hours": int(
                self.cancellation_notice_hours if self.cancellation_notice_hours is not None else -1
            ),
            "delay_reason": (self.delay_reason or "technical").strip().lower(),
            "ticket_price": float(self.ticket_price or 5000),
            "flight_time": (self.flight_time or "morning").strip().lower(),
            "day_of_week": int(self.day_of_week if self.day_of_week is not None else 0),
            "passenger_type": (self.passenger_type or "economy").strip().lower(),
            "overbooking": int(self.overbooking or 0),
            "denied_boarding": int(self.denied_boarding or 0),
            "domestic_international": (self.domestic_international or "domestic").strip().lower(),
            "departure_delay_minutes": int(self.departure_delay_minutes or delay),
            "arrival_delay_minutes": int(self.arrival_delay_minutes or delay),
            "weather_condition": (self.weather_condition or "clear").strip().lower(),
            "refund_status": (self.refund_status or "not_requested").strip().lower(),
            "alternative_flight_offered": int(self.alternative_flight_offered or 0),
        }

    def context_summary(self) -> dict[str, Any] | None:
        if not self.has_flight_context():
            return None
        return self.to_flight_record()
