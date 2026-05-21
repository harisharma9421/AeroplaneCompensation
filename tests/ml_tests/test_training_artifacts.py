from __future__ import annotations

import json
import os


ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_training_artifacts_exist_and_are_model_backed():
    metrics_path = os.path.join(ROOT, "models", "artifacts", "training_metrics.json")
    model_path = os.path.join(ROOT, "models", "artifacts", "compensation_model.pkl")
    assert os.path.exists(metrics_path)
    assert os.path.exists(model_path)
    with open(metrics_path, encoding="utf-8") as f:
        metrics = json.load(f)
    assert metrics["dataset_size"] >= 25_000
    assert metrics["feature_count"] >= 25
    assert metrics["validation_roc_auc"] > 0.5
    assert metrics["confusion_matrix"]
    assert metrics["feature_importances"]
