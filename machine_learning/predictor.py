"""Joblib model inference, probability calibration, and per-prediction SHAP explanations."""

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import shap
from sklearn.linear_model import LogisticRegression

from machine_learning.features import map_startup_input_to_model_row
from utils.config import get_settings
from utils.logger import get_logger

logger = get_logger(__name__)


class StartupSuccessPredictor:
    """Loads persisted Joblib model bundle and produces calibrated predictions + SHAP factors."""

    def __init__(
        self,
        model_path: Path | None = None,
        metadata_path: Path | None = None,
    ) -> None:
        settings = get_settings()
        self.model_path = model_path or settings.resolve_path(settings.ML_MODEL_PATH)
        self.metadata_path = metadata_path or settings.resolve_path(settings.ML_METADATA_PATH)
        self._bundle: dict[str, Any] | None = None
        self._metadata: dict[str, Any] = {}
        self.reload()

    def reload(self) -> None:
        """Load trained Joblib artifact bundle and JSON evaluation metrics from disk."""
        self._bundle = None
        self._metadata = {}

        if self.metadata_path.exists():
            try:
                self._metadata = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                logger.warning("Failed reading evaluation metadata %s: %s", self.metadata_path, exc)

        if self.model_path.exists():
            try:
                loaded = joblib.load(self.model_path)
                if isinstance(loaded, dict) and "predictor" in loaded:
                    self._bundle = loaded
                logger.info("Loaded trained ML bundle from %s", self.model_path)
            except Exception as exc:  # noqa: BLE001
                logger.error("Failed loading Joblib bundle %s: %s", self.model_path, exc)

    @property
    def is_ready(self) -> bool:
        return self._bundle is not None

    @property
    def metadata(self) -> dict[str, Any]:
        return dict(self._metadata)

    def _explain_instance(self, features_df: Any, top_n: int = 8) -> list[dict[str, Any]]:
        """Compute per-prediction SHAP feature contributions from explainer_pipeline."""
        if not self._bundle or "explainer_pipeline" not in self._bundle:
            return []
        pipe = self._bundle["explainer_pipeline"]
        try:
            preprocessor = pipe.named_steps["preprocessor"]
            classifier = pipe.named_steps["classifier"]
            feature_names = list(preprocessor.get_feature_names_out())
            X_trans = preprocessor.transform(features_df)
            if hasattr(X_trans, "toarray"):
                X_trans = X_trans.toarray()
            X_trans = np.asarray(X_trans, dtype=float)

            if isinstance(classifier, LogisticRegression):
                contrib = (X_trans[0] * classifier.coef_[0])
            else:
                explainer = shap.TreeExplainer(classifier)
                sv = explainer.shap_values(X_trans)
                arr = np.asarray(sv)
                if arr.ndim == 3:
                    contrib = arr[0, :, 1]
                elif arr.ndim == 2:
                    contrib = arr[0]
                else:
                    contrib = arr

            pairs = sorted(
                zip(feature_names, contrib),
                key=lambda item: abs(float(item[1])),
                reverse=True,
            )[:top_n]
            return [
                {
                    "feature": str(name).replace("num__", "").replace("cat__", ""),
                    "shap_contribution": round(float(val), 4),
                    "direction": "Positive" if float(val) >= 0 else "Negative",
                }
                for name, val in pairs
            ]
        except Exception as exc:  # noqa: BLE001
            logger.warning("Instance SHAP explanation fallback: %s", exc)
            return []

    def predict(self, startup_input: dict[str, Any]) -> dict[str, Any]:
        """Return statistical startup outcome estimate, calibration info, and SHAP explanation."""
        if not self.is_ready or self._bundle is None:
            return {
                "model_status": "not_trained",
                "evidence_sufficient": False,
                "predicted_outcome_category": "Insufficient Evidence (Model Not Trained)",
                "success_probability": None,
                "failure_probability": None,
                "model_name": None,
                "calibrated": False,
                "model_reliability": {
                    "note": "No trained model artifact found. Run python -m machine_learning.train.",
                },
                "important_factors": [],
                "global_shap_importance": [],
                "models_comparison": {},
                "explanation": (
                    "The ML prediction model has not been trained yet. "
                    "No synthetic probability was generated."
                ),
            }

        features_df, evidence_meta = map_startup_input_to_model_row(startup_input)
        expected_cols = self._bundle.get("feature_columns")
        if expected_cols:
            features_df = features_df[[c for c in expected_cols if c in features_df.columns]]

        predictor = self._bundle["predictor"]
        best_name = self._bundle.get("best_model_name", "Unknown")
        calibrated = bool(self._bundle.get("calibrated", False))

        best_metrics = self._metadata.get("models_comparison", {}).get(best_name, {})
        if calibrated and self._metadata.get("calibrated_best_metrics"):
            active_metrics = self._metadata["calibrated_best_metrics"]
        else:
            active_metrics = best_metrics

        if not evidence_meta["evidence_sufficient"]:
            return {
                "model_status": "insufficient_evidence",
                "evidence_sufficient": False,
                "predicted_outcome_category": "Insufficient Quantitative Evidence",
                "success_probability": None,
                "failure_probability": None,
                "model_name": best_name,
                "calibrated": calibrated,
                "model_reliability": {
                    "roc_auc": active_metrics.get("roc_auc"),
                    "f1_score": active_metrics.get("f1_score"),
                    "brier_score": active_metrics.get("brier_score"),
                    "signals_present": evidence_meta["signals_present"],
                    "signals_total": evidence_meta["signals_total"],
                    "domain_note": (
                        "Model trained on 6,295 historical Crunchbase startups (acquired vs closed, 2015 snapshot). "
                        "Provide industry, country, founding year, stage, and initial/available capital for a calibrated statistical estimate."
                    ),
                },
                "important_factors": [],
                "global_shap_importance": self._metadata.get("global_shap_importance", []),
                "models_comparison": self._metadata.get("models_comparison", {}),
                "explanation": (
                    "Insufficient historical funding/profile evidence was provided to run a defensible "
                    "statistical prediction against the Crunchbase venture-outcome model. Complete initial/available "
                    "capital, industry, country, and founding year to generate a statistical estimate."
                ),
            }

        prob_success = float(predictor.predict_proba(features_df)[0][1])
        prob_success = float(np.clip(prob_success, 0.0, 1.0))
        prob_failure = 1.0 - prob_success

        if prob_success >= 0.65:
            category = "Strong Historical Exit Alignment"
        elif prob_success >= 0.45:
            category = "Moderate / Mixed Outcome Alignment"
        else:
            category = "Elevated Historical Closure Risk"

        local_factors = self._explain_instance(features_df, top_n=8)
        top_pos = [
            f["feature"].replace("market_", "Sector: ").replace("country_code_", "Region: ").replace("_", " ").title()
            for f in local_factors if f["direction"] == "Positive"
        ][:2]
        top_neg = [
            f["feature"].replace("market_", "Sector: ").replace("country_code_", "Region: ").replace("_", " ").title()
            for f in local_factors if f["direction"] == "Negative"
        ][:2]

        explanation = (
            f"Estimated {prob_success * 100:.1f}% exit alignment and {prob_failure * 100:.1f}% closure risk "
            f"based on 6,295 historical startup outcomes (acquired vs. closed). "
            f"This is a statistical estimate, not a guarantee. "
            f"Top positive factors: {', '.join(top_pos) if top_pos else 'N/A'}; "
            f"top risk factors: {', '.join(top_neg) if top_neg else 'N/A'}."
        )

        return {
            "model_status": "ready",
            "evidence_sufficient": True,
            "predicted_outcome_category": category,
            "success_probability": round(prob_success * 100.0, 2),
            "failure_probability": round(prob_failure * 100.0, 2),
            "model_name": best_name,
            "calibrated": calibrated,
            "model_reliability": {
                "accuracy": active_metrics.get("accuracy"),
                "precision": active_metrics.get("precision"),
                "recall": active_metrics.get("recall"),
                "f1_score": active_metrics.get("f1_score"),
                "roc_auc": active_metrics.get("roc_auc"),
                "brier_score": active_metrics.get("brier_score"),
                "cv_roc_auc_mean": best_metrics.get("cv_roc_auc_mean"),
                "rows_trained": self._metadata.get("rows_train"),
                "rows_tested": self._metadata.get("rows_test"),
                "domain_note": (
                    "Trained on 2015-snapshot historical Crunchbase startups with documented acquired/closed outcomes. "
                    "Statistical estimate only — not a guarantee."
                ),
            },
            "important_factors": local_factors,
            "global_shap_importance": self._metadata.get("global_shap_importance", []),
            "models_comparison": self._metadata.get("models_comparison", {}),
            "explanation": explanation,
        }
