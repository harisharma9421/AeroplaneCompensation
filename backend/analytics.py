"""Airline, delay, model, and admin analytics endpoints."""

from __future__ import annotations

import json
import os

import pandas as pd
from fastapi import APIRouter, HTTPException

from backend.inference import model_status

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_CSV = os.path.join(ROOT, "data", "dataset.csv")
METRICS_PATH = os.path.join(ROOT, "models", "artifacts", "training_metrics.json")

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


def _dataset() -> pd.DataFrame:
    if not os.path.exists(DATA_CSV):
        raise HTTPException(503, "dataset not found; run python data/generate_dataset.py")
    return pd.read_csv(DATA_CSV)


@router.get("/airlines")
def airline_delay_analytics() -> dict:
    df = _dataset()
    grouped = df.groupby("airline").agg(
        flights=("airline", "size"),
        avg_delay=("delay_minutes", "mean"),
        cancellation_rate=("cancellation", "mean"),
        denied_boarding_rate=("denied_boarding", "mean"),
        eligibility_rate=("compensation_eligibility", "mean"),
        avg_compensation=("compensation_amount", "mean"),
    ).reset_index()
    return {"data": grouped.round(4).to_dict(orient="records")}


@router.get("/routes")
def route_congestion_analytics() -> dict:
    df = _dataset()
    df["route"] = df["source_airport"] + "-" + df["destination_airport"]
    grouped = df.groupby("route").agg(
        flights=("route", "size"),
        avg_delay=("delay_minutes", "mean"),
        weather_disruption_rate=("weather_condition", lambda s: float(s.isin(["storm", "fog", "wind"]).mean())),
        eligibility_rate=("compensation_eligibility", "mean"),
    ).sort_values("flights", ascending=False).head(25).reset_index()
    return {"data": grouped.round(4).to_dict(orient="records")}


@router.get("/explainability")
def explainability_dashboard() -> dict:
    if not os.path.exists(METRICS_PATH):
        raise HTTPException(503, "model metrics unavailable; train the model first")
    with open(METRICS_PATH, encoding="utf-8") as f:
        metrics = json.load(f)
    return {
        "model_status": model_status(),
        "feature_importances": metrics.get("feature_importances", []),
        "confusion_matrix": metrics.get("confusion_matrix"),
        "candidate_metrics": metrics.get("candidate_metrics"),
        "artifacts": metrics.get("artifacts"),
    }


@router.get("/admin")
def admin_panel_metrics() -> dict:
    df = _dataset()
    status = model_status()
    return {
        "dataset_size": int(len(df)),
        "airlines": int(df["airline"].nunique()),
        "routes": int((df["source_airport"] + "-" + df["destination_airport"]).nunique()),
        "overall_eligibility_rate": round(float(df["compensation_eligibility"].mean()), 4),
        "overall_cancellation_rate": round(float(df["cancellation"].mean()), 4),
        "avg_compensation": round(float(df["compensation_amount"].mean()), 2),
        "model": status,
    }
