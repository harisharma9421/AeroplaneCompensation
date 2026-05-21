from __future__ import annotations

from ml_service.evaluation.report import load_training_report


def top_features(limit: int = 20) -> list[dict]:
    report = load_training_report()
    return report.get("feature_importances", [])[:limit]
