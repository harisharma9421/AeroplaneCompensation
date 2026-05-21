"""Train and select the production compensation ML pipeline.

Outputs:
  models/artifacts/compensation_model.pkl
  models/artifacts/training_metrics.json
  models/feature_importance.png
  models/confusion_matrix.png
"""

from __future__ import annotations

import importlib.util
import json
import os
import pickle
import sys
from datetime import datetime, timezone
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, GradientBoostingRegressor, RandomForestClassifier, RandomForestRegressor
from sklearn.ensemble import StackingClassifier, StackingRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from models.preprocessing import CATEGORICAL_COLS, FEATURE_COLS, NUMERIC_COLS, TARGET_CAT, TARGET_CLS, TARGET_REG  # noqa: E402
from models.dual_headed_dnn import DualHeadedDNNRegressor  # noqa: E402

DATA_CSV = os.path.join(ROOT, "data", "dataset.csv")
MODEL_DIR = os.path.join(ROOT, "models")
ART_DIR = os.path.join(MODEL_DIR, "artifacts")
BUNDLE_PATH = os.path.join(ART_DIR, "compensation_model.pkl")
METRICS_PATH = os.path.join(ART_DIR, "training_metrics.json")


def _preprocessor(scale_numeric: bool) -> ColumnTransformer:
    numeric = Pipeline([("scaler", StandardScaler())]) if scale_numeric else "passthrough"
    return ColumnTransformer(
        [
            ("num", numeric, NUMERIC_COLS),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL_COLS),
        ],
        verbose_feature_names_out=False,
    )


def _candidate_models() -> dict[str, tuple[Any, Any, bool]]:
    candidates: dict[str, tuple[Any, Any, bool]] = {
        "RandomForest": (
            RandomForestClassifier(n_estimators=180, min_samples_leaf=8, class_weight="balanced", n_jobs=-1, random_state=42),
            RandomForestRegressor(n_estimators=180, min_samples_leaf=6, n_jobs=-1, random_state=42),
            False,
        ),
        "GradientBoosting": (
            GradientBoostingClassifier(n_estimators=160, learning_rate=0.055, max_depth=3, random_state=42),
            GradientBoostingRegressor(n_estimators=160, learning_rate=0.055, max_depth=3, random_state=42),
            False,
        ),
        "LogisticRegression": (
            LogisticRegression(max_iter=2000, class_weight="balanced", n_jobs=1, random_state=42),
            Ridge(alpha=1.0, random_state=42),
            True,
        ),
    }
    if importlib.util.find_spec("xgboost"):
        from xgboost import XGBClassifier, XGBRegressor
        candidates["XGBoost"] = (
            XGBClassifier(n_estimators=240, max_depth=4, learning_rate=0.045, subsample=0.9, colsample_bytree=0.9, eval_metric="logloss", random_state=42),
            XGBRegressor(n_estimators=240, max_depth=4, learning_rate=0.045, subsample=0.9, colsample_bytree=0.9, random_state=42),
            False,
        )
    if importlib.util.find_spec("catboost"):
        from catboost import CatBoostClassifier, CatBoostRegressor
        candidates["CatBoost"] = (
            CatBoostClassifier(iterations=300, depth=5, learning_rate=0.045, loss_function="Logloss", verbose=False, random_seed=42),
            CatBoostRegressor(iterations=300, depth=5, learning_rate=0.045, loss_function="RMSE", verbose=False, random_seed=42),
            False,
        )
    if importlib.util.find_spec("lightgbm"):
        from lightgbm import LGBMClassifier, LGBMRegressor
        candidates["LightGBM"] = (
            LGBMClassifier(n_estimators=260, max_depth=-1, learning_rate=0.045, subsample=0.9, colsample_bytree=0.9, class_weight="balanced", random_state=42, verbose=-1),
            LGBMRegressor(n_estimators=260, learning_rate=0.045, subsample=0.9, colsample_bytree=0.9, random_state=42, verbose=-1),
            False,
        )
    return candidates


def _classification_metrics(y_true: np.ndarray, prob: np.ndarray) -> dict[str, float]:
    pred = (prob >= 0.5).astype(int)
    return {
        "accuracy": float(accuracy_score(y_true, pred)),
        "precision": float(precision_score(y_true, pred, zero_division=0)),
        "recall": float(recall_score(y_true, pred, zero_division=0)),
        "f1": float(f1_score(y_true, pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, prob)),
    }


def _amount_metrics(y_true: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    return {
        "mae": float(mean_absolute_error(y_true, pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_true, pred))),
        "r2": float(r2_score(y_true, pred)),
    }


def _positive_probability(pipeline: Pipeline, X: pd.DataFrame) -> np.ndarray:
    proba = pipeline.predict_proba(X)
    return proba[:, 1]


def _plot_feature_importance(best_name: str, classifier: Pipeline, X_valid: pd.DataFrame, y_valid: pd.Series) -> list[dict[str, float]]:
    sample = X_valid.sample(min(2500, len(X_valid)), random_state=42)
    y_sample = y_valid.loc[sample.index]
    result = permutation_importance(classifier, sample, y_sample, scoring="roc_auc", n_repeats=5, random_state=42, n_jobs=1)
    rows = sorted(
        [{"feature": FEATURE_COLS[i], "importance": float(result.importances_mean[i])} for i in range(len(FEATURE_COLS))],
        key=lambda x: x["importance"],
        reverse=True,
    )
    top = rows[:15]
    plt.figure(figsize=(10, 6))
    plt.barh([r["feature"] for r in reversed(top)], [r["importance"] for r in reversed(top)])
    plt.title(f"{best_name} permutation feature importance")
    plt.xlabel("Mean ROC-AUC decrease")
    plt.tight_layout()
    plt.savefig(os.path.join(MODEL_DIR, "feature_importance.png"), dpi=150)
    plt.close()
    return rows


def _plot_confusion_matrix(y_true: np.ndarray, prob: np.ndarray) -> list[list[int]]:
    pred = (prob >= 0.5).astype(int)
    cm = confusion_matrix(y_true, pred)
    ConfusionMatrixDisplay(cm, display_labels=["not eligible", "eligible"]).plot(values_format="d")
    plt.tight_layout()
    plt.savefig(os.path.join(MODEL_DIR, "confusion_matrix.png"), dpi=150)
    plt.close()
    return cm.astype(int).tolist()


def main() -> None:
    os.makedirs(ART_DIR, exist_ok=True)
    if not os.path.exists(DATA_CSV):
        raise SystemExit(f"dataset not found at {DATA_CSV}; run python data/generate_dataset.py")

    df = pd.read_csv(DATA_CSV)
    missing = [c for c in FEATURE_COLS + [TARGET_CLS, TARGET_CAT, TARGET_REG] if c not in df.columns]
    if missing:
        raise SystemExit(f"dataset missing columns: {missing}")

    X = df[FEATURE_COLS]
    y = df[TARGET_CLS].astype(int)
    y_category = df[TARGET_CAT].astype(str)
    amount = df[TARGET_REG].astype(float)
    X_train, X_valid, y_train, y_valid, y_cat_train, y_cat_valid, amount_train, amount_valid = train_test_split(
        X, y, y_category, amount, test_size=0.2, stratify=y, random_state=42
    )

    reports: dict[str, Any] = {}
    fitted: dict[str, tuple[Pipeline, Pipeline]] = {}
    candidates = _candidate_models()
    print("\n=== training DualHeadedDNN ===")
    dual = DualHeadedDNNRegressor(_preprocessor(True), random_state=42)
    dual.fit(X_train, y_train, amount_train)
    dual_prob = dual.predict_proba(X_valid)[:, 1]
    dual_amount_pred = np.clip(dual.predict(X_valid.loc[y_valid == 1]), 0, None)
    reports["DualHeadedDNN"] = {
        "classifier": _classification_metrics(y_valid.to_numpy(), dual_prob),
        "cross_validation": {
            "method": "single shared MLP trunk with eligibility and amount heads",
            "regularization": "early_stopping, alpha=0.001",
        },
        "regressor": _amount_metrics(amount_valid.loc[y_valid == 1].to_numpy(), dual_amount_pred),
    }
    fitted["DualHeadedDNN"] = (dual, dual)
    print(json.dumps(reports["DualHeadedDNN"], indent=2))

    for name, (classifier, regressor, scale_numeric) in candidates.items():
        print(f"\n=== training {name} ===")
        cls_pipe = Pipeline([("preprocess", _preprocessor(scale_numeric)), ("model", classifier)])
        reg_pipe = Pipeline([("preprocess", _preprocessor(scale_numeric)), ("model", regressor)])
        cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
        cv_scores = cross_validate(
            cls_pipe,
            X_train,
            y_train,
            cv=cv,
            scoring={"roc_auc": "roc_auc", "f1": "f1", "accuracy": "accuracy"},
            n_jobs=1,
        )
        cls_pipe.fit(X_train, y_train)
        eligible_mask = y_train == 1
        reg_pipe.fit(X_train.loc[eligible_mask], amount_train.loc[eligible_mask])

        prob = _positive_probability(cls_pipe, X_valid)
        amount_pred = np.clip(reg_pipe.predict(X_valid.loc[y_valid == 1]), 0, None)
        cls_report = _classification_metrics(y_valid.to_numpy(), prob)
        reg_report = _amount_metrics(amount_valid.loc[y_valid == 1].to_numpy(), amount_pred)
        reports[name] = {
            "classifier": cls_report,
            "cross_validation": {
                "roc_auc_mean": float(np.mean(cv_scores["test_roc_auc"])),
                "roc_auc_std": float(np.std(cv_scores["test_roc_auc"])),
                "f1_mean": float(np.mean(cv_scores["test_f1"])),
                "accuracy_mean": float(np.mean(cv_scores["test_accuracy"])),
            },
            "regressor": reg_report,
        }
        fitted[name] = (cls_pipe, reg_pipe)
        print(json.dumps(reports[name], indent=2))

    if len(candidates) >= 3:
        print("\n=== training StackingEnsemble ===")
        stack_estimators = [
            ("rf", RandomForestClassifier(n_estimators=120, min_samples_leaf=10, class_weight="balanced", n_jobs=-1, random_state=42)),
            ("gb", GradientBoostingClassifier(n_estimators=140, learning_rate=0.055, max_depth=3, random_state=42)),
            ("lr", LogisticRegression(max_iter=2000, class_weight="balanced", n_jobs=1, random_state=42)),
        ]
        stack_cls = StackingClassifier(
            estimators=stack_estimators,
            final_estimator=LogisticRegression(max_iter=1000, class_weight="balanced", n_jobs=1),
            cv=3,
            stack_method="predict_proba",
            n_jobs=1,
        )
        stack_reg = StackingRegressor(
            estimators=[
                ("rf", RandomForestRegressor(n_estimators=120, min_samples_leaf=8, n_jobs=-1, random_state=42)),
                ("gb", GradientBoostingRegressor(n_estimators=140, learning_rate=0.055, max_depth=3, random_state=42)),
                ("ridge", Ridge(alpha=1.0, random_state=42)),
            ],
            final_estimator=Ridge(alpha=0.5, random_state=42),
            cv=3,
            n_jobs=1,
        )
        cls_pipe = Pipeline([("preprocess", _preprocessor(True)), ("model", stack_cls)])
        reg_pipe = Pipeline([("preprocess", _preprocessor(True)), ("model", stack_reg)])
        cls_pipe.fit(X_train, y_train)
        eligible_mask = y_train == 1
        reg_pipe.fit(X_train.loc[eligible_mask], amount_train.loc[eligible_mask])
        prob = _positive_probability(cls_pipe, X_valid)
        amount_pred = np.clip(reg_pipe.predict(X_valid.loc[y_valid == 1]), 0, None)
        reports["StackingEnsemble"] = {
            "classifier": _classification_metrics(y_valid.to_numpy(), prob),
            "cross_validation": {"cv_folds": 3, "method": "internal stacking cross validation"},
            "regressor": _amount_metrics(amount_valid.loc[y_valid == 1].to_numpy(), amount_pred),
        }
        fitted["StackingEnsemble"] = (cls_pipe, reg_pipe)
        print(json.dumps(reports["StackingEnsemble"], indent=2))

    best_name = max(reports, key=lambda n: (reports[n]["classifier"]["roc_auc"], reports[n]["classifier"]["f1"]))
    best_classifier, best_regressor = fitted[best_name]
    category_model = Pipeline([
        ("preprocess", _preprocessor(False)),
        ("model", GradientBoostingClassifier(n_estimators=140, learning_rate=0.055, max_depth=3, random_state=42)),
    ])
    category_model.fit(X_train, y_cat_train)
    category_accuracy = float(accuracy_score(y_cat_valid, category_model.predict(X_valid)))
    best_train_prob = _positive_probability(best_classifier, X_train)
    best_train_report = _classification_metrics(y_train.to_numpy(), best_train_prob)
    best_prob = _positive_probability(best_classifier, X_valid)
    cm = _plot_confusion_matrix(y_valid.to_numpy(), best_prob)
    importances = _plot_feature_importance(best_name, best_classifier, X_valid, y_valid)

    metrics = {
        "model_loaded_status": True,
        "model_type": best_classifier.named_steps["model"].__class__.__name__,
        "model_used": best_name,
        "dual_headed_dnn": {
            "enabled": True,
            "architecture": "Shared MLP layers (96, 48, 24) feeding eligibility probability and compensation amount heads",
            "features": FEATURE_COLS,
            "selected_as_production": best_name == "DualHeadedDNN",
            "validation": reports["DualHeadedDNN"],
        },
        "ensemble_strategy": "Candidate selection across DualHeadedDNN, RandomForest, GradientBoosting, Logistic/Ridge, optional XGBoost, optional CatBoost, optional LightGBM, and stacking ensemble.",
        "candidate_metrics": reports,
        "training_accuracy": best_train_report["accuracy"],
        "training_precision": best_train_report["precision"],
        "training_recall": best_train_report["recall"],
        "training_f1": best_train_report["f1"],
        "training_roc_auc": best_train_report["roc_auc"],
        "validation_accuracy": reports[best_name]["classifier"]["accuracy"],
        "validation_precision": reports[best_name]["classifier"]["precision"],
        "validation_recall": reports[best_name]["classifier"]["recall"],
        "validation_f1": reports[best_name]["classifier"]["f1"],
        "validation_roc_auc": reports[best_name]["classifier"]["roc_auc"],
        "compensation_range_accuracy": category_accuracy,
        "regression_metrics_eligible_only": reports[best_name]["regressor"],
        "confusion_matrix": cm,
        "dataset_size": int(len(df)),
        "train_rows": int(len(X_train)),
        "validation_rows": int(len(X_valid)),
        "feature_count": int(len(FEATURE_COLS)),
        "raw_features": FEATURE_COLS,
        "last_training_timestamp": datetime.now(timezone.utc).isoformat(),
        "skipped_models": {
            "XGBoost": importlib.util.find_spec("xgboost") is None,
            "CatBoost": importlib.util.find_spec("catboost") is None,
            "LightGBM": importlib.util.find_spec("lightgbm") is None,
        },
        "feature_importances": importances,
        "artifacts": {
            "bundle": BUNDLE_PATH,
            "metrics": METRICS_PATH,
            "feature_importance_chart": os.path.join(MODEL_DIR, "feature_importance.png"),
            "confusion_matrix_chart": os.path.join(MODEL_DIR, "confusion_matrix.png"),
        },
    }

    with open(BUNDLE_PATH, "wb") as f:
        pickle.dump({"classifier": best_classifier, "regressor": best_regressor, "category_model": category_model, "metrics": metrics}, f)
    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print(f"\nselected model: {best_name}")
    print(f"saved {BUNDLE_PATH}")
    print(f"saved {METRICS_PATH}")


if __name__ == "__main__":
    main()
