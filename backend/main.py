"""FastAPI entry point for the Flight Compensation Prediction System."""

from __future__ import annotations

import json
import logging
import os
import sys

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

from backend.auth import router as auth_router  # noqa: E402
from backend.analytics import router as analytics_router  # noqa: E402
from backend.booking import router as booking_router  # noqa: E402
from backend.db import get_db  # noqa: E402
from backend.flights import router as flights_router  # noqa: E402
from backend.history import persist_prediction, router as history_router  # noqa: E402
from backend.inference import ModelNotTrainedError, model_status, predict_one  # noqa: E402
from backend.langchain_assistant import chat_general, explain  # noqa: E402
from backend.models import User  # noqa: E402
from backend.schemas import (  # noqa: E402
    ChatRequest,
    ExplainRequest,
    ExplainResponse,
    FlightInput,
    PredictionResponse,
)
from backend.security import get_optional_user  # noqa: E402

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))

app = FastAPI(
    title="Flight Compensation Prediction System (India - DGCA)",
    version="2.0.0",
    description=(
        "Machine-learning system that predicts Indian flight compensation. "
        "Business decisions come from the serialized trained model; rules are limited to input validation."
    ),
)

_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174",
).split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in _origins if o.strip()],
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1):51[0-9]{2}$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(history_router)
app.include_router(flights_router)
app.include_router(booking_router)
app.include_router(analytics_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/meta")
def meta() -> dict:
    meta_path = os.path.join(ROOT, "models", "artifacts", "training_metrics.json")
    if not os.path.exists(meta_path):
        raise HTTPException(503, "models not trained yet")
    with open(meta_path, encoding="utf-8") as f:
        return json.load(f)


@app.get("/api/model-status")
def api_model_status() -> dict:
    try:
        return model_status()
    except ModelNotTrainedError as e:
        raise HTTPException(503, str(e))


@app.post("/predict", response_model=PredictionResponse)
def predict(
    payload: FlightInput,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
) -> PredictionResponse:
    try:
        body = payload.to_record()
        result = predict_one(body)
    except ModelNotTrainedError as e:
        raise HTTPException(503, str(e))
    except ValueError as e:
        raise HTTPException(422, str(e))
    result_dict = result.to_dict()
    if user is not None:
        persist_prediction(db, user, body, result_dict)
    return PredictionResponse(**result_dict)


@app.post("/explain", response_model=ExplainResponse)
def explain_post(
    payload: ExplainRequest,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
) -> ExplainResponse:
    try:
        body = payload.to_record()
        question = body.pop("question", None)
        result = predict_one(body)
    except ModelNotTrainedError as e:
        raise HTTPException(503, str(e))
    except ValueError as e:
        raise HTTPException(422, str(e))
    text = explain(result, body, question)
    result_dict = result.to_dict()
    if user is not None:
        persist_prediction(db, user, body, result_dict)
    return ExplainResponse(**result_dict, explanation=text, question=question)


@app.post("/chat")
def chat(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
) -> dict:
    question = payload.question.strip()
    flight_ctx = payload.context_summary()

    if payload.has_flight_context():
        try:
            body = payload.to_flight_record()
            result = predict_one(body)
            text = explain(result, body, question)
            result_dict = result.to_dict()
            if user is not None:
                persist_prediction(db, user, body, result_dict)
            return {"explanation": text, "prediction": result_dict, "mode": "ml+groq"}
        except ModelNotTrainedError:
            return {
                "explanation": chat_general(question, flight_ctx),
                "prediction": None,
                "mode": "groq",
            }
        except ValueError as e:
            raise HTTPException(422, str(e))

    return {
        "explanation": chat_general(question, flight_ctx),
        "prediction": None,
        "mode": "groq",
    }


@app.get("/chat/status")
def chat_status() -> dict:
    from backend.langchain_assistant import GROQ_MODEL, _groq_configured

    return {"configured": _groq_configured(), "provider": "groq", "model": GROQ_MODEL}


@app.get("/explain", response_model=ExplainResponse)
def explain_get(
    airline: str,
    source_airport: str,
    destination_airport: str,
    distance_km: float,
    delay_minutes: int,
    delay_reason: str,
    ticket_price: float,
    cancellation: int = 0,
    cancellation_notice_hours: int = -1,
    flight_time: str = "morning",
    day_of_week: int = 0,
    passenger_type: str = "economy",
    question: str | None = None,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
) -> ExplainResponse:
    req = ExplainRequest(
        airline=airline,
        source_airport=source_airport,
        destination_airport=destination_airport,
        distance_km=distance_km,
        delay_minutes=delay_minutes,
        cancellation=cancellation,
        cancellation_notice_hours=cancellation_notice_hours,
        delay_reason=delay_reason,
        ticket_price=ticket_price,
        flight_time=flight_time,
        day_of_week=day_of_week,
        passenger_type=passenger_type,
        question=question,
    )
    return explain_post(req, db, user)
