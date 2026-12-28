"""Train, cross-validate, calibrate, explain (SHAP), and persist startup ML models."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import shap
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from xgboost import XGBClassifier

from dataset.preprocess import ML_CATEGORICAL_FEATURES, ML_NUMERIC_FEATURES, build_preprocessor
from utils.config import PROJECT_ROOT, get_settings
from utils.logger import get_logger

logger = get_logger(__name__)

LABELED_DATASET_PATH = PROJECT_ROOT / "dataset" / "processed" / "startups_ml_labeled.csv"


def _evaluate_binary_classifier(y_true: np.ndarray, y_pred: np.ndarray, y_prob: np.ndarray) -> dict[str, Any]:
    cm = confusion_matrix(y_true, y_pred).tolist()
    report = classification_report(y_true, y_pred, output_dict=True, zero_division=0)
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
        "brier_score": round(float(brier_score_loss(y_true, y_prob)), 4),
        "confusion_matrix": cm,
        "classification_report": report,
    }


def _compute_global_shap(
    fitted_pipeline: Pipeline,
    X_sample: pd.DataFrame,
    top_n: int = 15,
) -> list[dict[str, Any]]:
    """Compute mean |SHAP| feature importance using SHAP on transformed features."""
    preprocessor = fitted_pipeline.named_steps["preprocessor"]
    classifier = fitted_pipeline.named_steps["classifier"]
    feature_names = list(preprocessor.get_feature_names_out())
    X_trans = preprocessor.transform(X_sample)
    if hasattr(X_trans, "toarray"):
        X_trans = X_trans.toarray()
    X_trans = np.asarray(X_trans, dtype=float)

    try:
        if isinstance(classifier, LogisticRegression):
            explainer = shap.LinearExplainer(classifier, X_trans)
            shap_vals = explainer.shap_values(X_trans)
        else:
            explainer = shap.TreeExplainer(classifier)
            shap_vals = explainer.shap_values(X_trans)

        arr = np.asarray(shap_vals)
        if arr.ndim == 3:
            # For binary classifiers returning (n_samples, n_features, 2), pick positive class 1
            arr = arr[:, :, 1]
        mean_abs = np.abs(arr).mean(axis=0)
    except Exception as exc:  # noqa: BLE001
        logger.warning("SHAP computation fell back to model importances: %s", exc)
        if hasattr(classifier, "feature_importances_"):
            mean_abs = np.asarray(classifier.feature_importances_, dtype=float)
        elif hasattr(classifier, "coef_"):
            mean_abs = np.abs(np.asarray(classifier.coef_[0], dtype=float))
        else:
            return []

    pairs = sorted(
        zip(feature_names, mean_abs),
        key=lambda item: float(item[1]),
        reverse=True,
    )[:top_n]
    return [
        {"feature": str(name), "mean_abs_shap": round(float(val), 5)}
        for name, val in pairs
    ]


def train_and_evaluate_models(
    dataset_path: Path | None = None,
    model_output_path: Path | None = None,
    metadata_output_path: Path | None = None,
) -> dict[str, Any]:
    """Train, cross-validate, calibrate, and compare 5 ML classifiers on historical data."""
    src = dataset_path or LABELED_DATASET_PATH
    if not src.exists():
        raise FileNotFoundError(
            f"Labeled dataset not found at {src}. Run `python -m dataset.preprocess` first."
        )

    df = pd.read_csv(src, low_memory=False)
    num_cols = [c for c in ML_NUMERIC_FEATURES if c in df.columns]
    cat_cols = [c for c in ML_CATEGORICAL_FEATURES if c in df.columns]
    feature_cols = num_cols + cat_cols

    X = df[feature_cols]
    y = df["target_success"].astype(int).values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    candidates = {
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
        "Decision Tree": DecisionTreeClassifier(max_depth=6, min_samples_leaf=20, class_weight="balanced", random_state=42),
        "Random Forest": RandomForestClassifier(
            n_estimators=250, max_depth=12, min_samples_leaf=10, class_weight="balanced", random_state=42, n_jobs=-1
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=200, learning_rate=0.05, max_depth=4, random_state=42
        ),
        "XGBoost": XGBClassifier(
            n_estimators=250,
            max_depth=5,
            learning_rate=0.05,
            subsample=0.85,
            colsample_bytree=0.85,
            eval_metric="logloss",
            random_state=42,
            n_jobs=-1,
        ),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    comparison: dict[str, dict[str, Any]] = {}
    fitted_pipelines: dict[str, Pipeline] = {}

    for name, estimator in candidates.items():
        logger.info("Training & cross-validating %s ...", name)
        pipe = Pipeline(
            steps=[
                ("preprocessor", build_preprocessor(num_cols, cat_cols)),
                ("classifier", estimator),
            ]
        )
        cv_res = cross_validate(
            pipe,
            X_train,
            y_train,
            cv=cv,
            scoring={"roc_auc": "roc_auc", "f1": "f1", "accuracy": "accuracy"},
            n_jobs=-1,
        )
        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)
        y_prob = pipe.predict_proba(X_test)[:, 1]
        holdout_metrics = _evaluate_binary_classifier(y_test, y_pred, y_prob)

        comparison[name] = {
            **holdout_metrics,
            "cv_roc_auc_mean": round(float(cv_res["test_roc_auc"].mean()), 4),
            "cv_roc_auc_std": round(float(cv_res["test_roc_auc"].std()), 4),
            "cv_f1_mean": round(float(cv_res["test_f1"].mean()), 4),
            "cv_accuracy_mean": round(float(cv_res["test_accuracy"].mean()), 4),
        }
        fitted_pipelines[name] = pipe
        logger.info(
            "%s | Holdout ROC-AUC=%.4f, F1=%.4f, Acc=%.4f, CV ROC-AUC=%.4f",
            name,
            holdout_metrics["roc_auc"],
            holdout_metrics["f1_score"],
            holdout_metrics["accuracy"],
            comparison[name]["cv_roc_auc_mean"],
        )

    best_name = max(comparison.keys(), key=lambda k: (comparison[k]["roc_auc"], comparison[k]["cv_roc_auc_mean"]))
    best_pipe = fitted_pipelines[best_name]

    # Calibrate probabilities via isotonic regression if it improves or preserves Brier score
    calibrated_pipe = CalibratedClassifierCV(best_pipe, method="isotonic", cv=5)
    calibrated_pipe.fit(X_train, y_train)
    cal_prob = calibrated_pipe.predict_proba(X_test)[:, 1]
    cal_pred = (cal_prob >= 0.5).astype(int)
    cal_metrics = _evaluate_binary_classifier(y_test, cal_pred, cal_prob)

    use_calibrated = cal_metrics["brier_score"] <= comparison[best_name]["brier_score"]
    selected_predictor = calibrated_pipe if use_calibrated else best_pipe

    sample_n = min(400, len(X_test))
    global_shap = _compute_global_shap(best_pipe, X_test.iloc[:sample_n], top_n=15)

    settings = get_settings()
    model_path = model_output_path or settings.resolve_path(settings.ML_MODEL_PATH)
    meta_path = metadata_output_path or settings.resolve_path(settings.ML_METADATA_PATH)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    meta_path.parent.mkdir(parents=True, exist_ok=True)

    artifact_bundle = {
        "best_model_name": best_name,
        "calibrated": use_calibrated,
        "predictor": selected_predictor,
        "explainer_pipeline": best_pipe,
        "feature_columns": feature_cols,
    }
    joblib.dump(artifact_bundle, model_path)

    evaluation_payload: dict[str, Any] = {
        "best_model_name": best_name,
        "probability_calibrated": use_calibrated,
        "dataset_source": "Crunchbase Startup Investments Historical Snapshot (acquired=1 vs closed=0)",
        "dataset_file": str(src.relative_to(PROJECT_ROOT)).replace("\\", "/"),
        "rows_total": int(len(df)),
        "rows_train": int(len(X_train)),
        "rows_test": int(len(X_test)),
        "positive_class_rate": round(float(y.mean()), 4),
        "feature_columns": feature_cols,
        "models_comparison": comparison,
        "calibrated_best_metrics": cal_metrics,
        "global_shap_importance": global_shap,
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    meta_path.write_text(json.dumps(evaluation_payload, indent=2), encoding="utf-8")
    logger.info("Persisted model bundle (%s, calibrated=%s) to %s", best_name, use_calibrated, model_path)
    return evaluation_payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train and compare startup success ML models.")
    parser.add_argument("--dataset", type=Path, default=LABELED_DATASET_PATH)
    args = parser.parse_args()
    res = train_and_evaluate_models(dataset_path=args.dataset)
    print(json.dumps({
        "best_model_name": res["best_model_name"],
        "probability_calibrated": res["probability_calibrated"],
        "best_metrics": res["models_comparison"][res["best_model_name"]],
        "calibrated_best_metrics": res["calibrated_best_metrics"],
        "top_5_shap": res["global_shap_importance"][:5],
    }, indent=2))
