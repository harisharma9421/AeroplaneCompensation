"""Serving-side ML inference.

Only impossible-value validation happens here. Eligibility, amount, confidence,
and explanation factors are derived from the serialized model bundle trained by
``python models/train.py``.
"""

from __future__ import annotations

import json
import logging
import os
import pickle
import time
import uuid
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import numpy as np

from models.preprocessing import FEATURE_COLS, frame_from_records, normalize_record

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART_DIR = os.path.join(ROOT, "models", "artifacts")
BUNDLE_PATH = os.path.join(ART_DIR, "compensation_model.pkl")
METRICS_PATH = os.path.join(ART_DIR, "training_metrics.json")

logger = logging.getLogger("backend.inference")


class ModelNotTrainedError(RuntimeError):
    pass


@dataclass
class PredictionResult:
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
    entitlements: list[str]
    reasoning: str
    dgca_clause: str = "DGCA CAR Section-3 Series M Part IV factors learned by model"
    rule_adjustments: list[str] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "eligibility": self.eligibility,
            "eligibility_probability": round(self.eligibility_probability, 4),
            "compensation_amount_inr": self.compensation_amount_inr,
            "compensation_range_category": self.compensation_range_category,
            "raw_model_amount_inr": round(self.raw_model_amount_inr, 2),
            "confidence": round(self.confidence, 4),
            "top_factors": self.top_factors,
            "feature_contributions": self.feature_contributions,
            "model_used": self.model_used,
            "model_type": self.model_type,
            "prediction_trace_id": self.prediction_trace_id,
            "feature_vector": self.feature_vector,
            "prediction_probabilities": self.prediction_probabilities,
            "rule_adjustments": self.rule_adjustments or [],
            "entitlements": self.entitlements,
            "dgca_clause": self.dgca_clause,
            "reasoning": self.reasoning,
            "disclaimer": (
                "Advisory ML prediction. Final compensation is determined by the airline "
                "and applicable DGCA process."
            ),
        }


@lru_cache(maxsize=1)
def _load() -> dict[str, Any]:
    if not os.path.exists(BUNDLE_PATH) or not os.path.exists(METRICS_PATH):
        raise ModelNotTrainedError(
            f"trained model bundle missing at {BUNDLE_PATH}; run python data/generate_dataset.py && python models/train.py"
        )
    with open(BUNDLE_PATH, "rb") as f:
        bundle = pickle.load(f)
    with open(METRICS_PATH, encoding="utf-8") as f:
        metrics = json.load(f)
    bundle["metrics"] = metrics
    logger.info(
        "ML model loaded: model_used=%s model_type=%s validation_accuracy=%.4f feature_count=%s",
        metrics.get("model_used"),
        metrics.get("model_type"),
        float(metrics.get("validation_accuracy", 0)),
        metrics.get("feature_count"),
    )
    return bundle


def _validate(record: dict[str, Any]) -> None:
    numeric_limits = {
        "distance_km": (1, 20_000),
        "delay_minutes": (0, 2_000),
        "departure_delay_minutes": (0, 2_000),
        "arrival_delay_minutes": (0, 2_000),
        "ticket_price": (0, 1_000_000),
        "cancellation_notice_hours": (-1, 8_760),
    }
    for key, (low, high) in numeric_limits.items():
        value = float(record[key])
        if value < low or value > high:
            raise ValueError(f"{key}={value} is outside accepted range [{low}, {high}]")
    for key in ("cancellation", "overbooking", "denied_boarding", "alternative_flight_offered"):
        if int(record[key]) not in (0, 1):
            raise ValueError(f"{key} must be 0 or 1")


def _probability(bundle: dict[str, Any], record: dict[str, Any]) -> float:
    frame = frame_from_records([record])
    return float(bundle["classifier"].predict_proba(frame)[0, 1])


def _explain_by_perturbation(bundle: dict[str, Any], record: dict[str, Any], base_prob: float) -> list[dict[str, float | str]]:
    metrics = bundle.get("metrics", {})
    importances = {r["feature"]: abs(float(r["importance"])) for r in metrics.get("feature_importances", [])}
    candidate_features = sorted(FEATURE_COLS, key=lambda f: importances.get(f, 0), reverse=True)[:12]
    rows: list[dict[str, float | str]] = []
    defaults = {
        "delay_minutes": 0,
        "departure_delay_minutes": 0,
        "arrival_delay_minutes": 0,
        "cancellation": 0,
        "cancellation_notice_hours": -1,
        "overbooking": 0,
        "denied_boarding": 0,
        "distance_km": 850,
        "ticket_price": 5000,
        "day_of_week": 2,
        "alternative_flight_offered": 0,
        "delay_reason": "operational",
        "weather_condition": "clear",
        "refund_status": "not_requested",
        "passenger_type": "economy",
        "domestic_international": "domestic",
    }
    for feature in candidate_features:
        if feature not in defaults:
            continue
        mutated = dict(record)
        mutated[feature] = defaults[feature]
        try:
            mutated_prob = _probability(bundle, mutated)
        except Exception:
            continue
        delta = base_prob - mutated_prob
        rows.append({"feature": feature, "contribution": round(float(delta), 5), "direction": "raises" if delta >= 0 else "lowers"})
    return sorted(rows, key=lambda r: abs(float(r["contribution"])), reverse=True)[:5]


def _explain_by_shap(bundle: dict[str, Any], record: dict[str, Any]) -> list[dict[str, float | str]]:
    try:
        import shap
        classifier = bundle["classifier"]
        preprocessor = classifier.named_steps["preprocess"]
        model = classifier.named_steps["model"]
        if model.__class__.__name__ not in {"GradientBoostingClassifier", "RandomForestClassifier"}:
            return []
        frame = frame_from_records([record])
        transformed = preprocessor.transform(frame)
        names = preprocessor.get_feature_names_out()
        explainer = shap.TreeExplainer(model)
        values = explainer.shap_values(transformed)
        if isinstance(values, list):
            values = values[-1]
        values = np.asarray(values)
        if values.ndim == 3:
            values = values[:, :, -1]
        grouped: dict[str, float] = {}
        for name, value in zip(names, values[0]):
            raw = str(name).split("_", 1)[0] if str(name).startswith("cat__") else str(name)
            raw = raw.replace("num__", "")
            for feature in FEATURE_COLS:
                if raw == feature or str(name).startswith(feature + "_"):
                    grouped[feature] = grouped.get(feature, 0.0) + float(value)
                    break
        rows = [
            {"feature": feature, "contribution": round(value, 5), "direction": "raises" if value >= 0 else "lowers"}
            for feature, value in grouped.items()
        ]
        return sorted(rows, key=lambda r: abs(float(r["contribution"])), reverse=True)[:5]
    except Exception as exc:
        logger.debug("SHAP explanation unavailable, falling back to perturbation: %s", exc)
        return []


def _entitlements(record: dict[str, Any], eligible: bool) -> list[str]:
    entitlements: list[str] = []
    if bool(record["cancellation"]) or bool(record["denied_boarding"]) or record["delay_minutes"] >= 360:
        entitlements.append("refund_or_alternative_assessment")
    if record["delay_minutes"] >= 120:
        entitlements.append("meals_refreshments_assessment")
    if eligible:
        entitlements.append("cash_compensation_assessment")
    return entitlements


def _reasoning(eligible: bool, amount: int, prob: float, factors: list[str], model_name: str) -> str:
    decision = "eligible" if eligible else "not eligible"
    return (
        f"{model_name} predicted {decision} with probability {prob:.2%}. "
        f"The estimated compensation is INR {amount:,}. "
        f"Top model factors: {', '.join(factors) if factors else 'no dominant factor'}."
    )


def predict_one(payload: dict[str, Any]) -> PredictionResult:
    started = time.perf_counter()
    bundle = _load()
    record = normalize_record(payload)
    _validate(record)
    frame = frame_from_records([record])
    trace_id = str(uuid.uuid4())

    probability = float(bundle["classifier"].predict_proba(frame)[0, 1])
    eligible = probability >= 0.5
    raw_amount = float(max(0.0, bundle["regressor"].predict(frame)[0]))
    amount = int(round(raw_amount if eligible else 0.0))
    if "category_model" in bundle:
        category = str(bundle["category_model"].predict(frame)[0])
    else:
        category = "none" if amount == 0 else "low" if amount <= 2500 else "medium" if amount <= 7500 else "high"
    confidence = max(probability, 1.0 - probability)
    probabilities = {"not_eligible": round(1.0 - probability, 6), "eligible": round(probability, 6)}
    contributions = _explain_by_shap(bundle, record) or _explain_by_perturbation(bundle, record, probability)
    top_factors = [str(r["feature"]) for r in contributions]
    metrics = bundle["metrics"]

    logger.info("prediction_trace_id=%s model=%s", trace_id, metrics.get("model_used"))
    logger.info("feature_vector=%s", json.dumps(record, sort_keys=True))
    logger.info("prediction_probabilities=%s", json.dumps(probabilities, sort_keys=True))
    logger.info("top_contributing_features=%s", json.dumps(contributions))
    logger.info("inference_timing_ms=%.2f trace_id=%s", (time.perf_counter() - started) * 1000, trace_id)

    return PredictionResult(
        eligibility=eligible,
        eligibility_probability=probability,
        compensation_amount_inr=amount,
        compensation_range_category=category,
        raw_model_amount_inr=raw_amount,
        confidence=confidence,
        top_factors=top_factors,
        feature_contributions=contributions,
        model_used=str(metrics.get("model_used", "unknown")),
        model_type=str(metrics.get("model_type", "unknown")),
        prediction_trace_id=trace_id,
        feature_vector=record,
        prediction_probabilities=probabilities,
        entitlements=_entitlements(record, eligible),
        reasoning=_reasoning(eligible, amount, probability, top_factors, str(metrics.get("model_used", "model"))),
    )


def model_status() -> dict[str, Any]:
    bundle = _load()
    metrics = bundle["metrics"]
    return {
        "model_loaded_status": True,
        "model_type": metrics.get("model_type"),
        "model_used": metrics.get("model_used"),
        "training_accuracy": metrics.get("training_accuracy"),
        "validation_accuracy": metrics.get("validation_accuracy"),
        "dataset_size": metrics.get("dataset_size"),
        "last_training_timestamp": metrics.get("last_training_timestamp"),
        "feature_count": metrics.get("feature_count"),
        "validation_precision": metrics.get("validation_precision"),
        "validation_recall": metrics.get("validation_recall"),
        "validation_f1": metrics.get("validation_f1"),
        "validation_roc_auc": metrics.get("validation_roc_auc"),
        "dual_headed_dnn": metrics.get("dual_headed_dnn"),
        "ensemble_strategy": metrics.get("ensemble_strategy"),
    }
