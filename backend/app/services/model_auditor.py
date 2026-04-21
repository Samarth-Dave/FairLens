"""
Model auditor service — computes all fairness metrics on a trained model.
"""
from __future__ import annotations

import logging
import joblib

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score

from app.core.storage import download_to_tmpfile
from app.services import firestore_repo as repo
from app.services.explainer import narrate_model_audit
from app.services.shap_explainer import global_and_per_group
from app.utils.metrics import (
    demographic_parity,
    equal_opportunity,
    equalized_odds,
    disparate_impact_ratio,
    overall_risk_score,
)
from app.utils.file_parsing import read_tabular

logger = logging.getLogger(__name__)

THRESHOLDS = {
    "demographic_parity": 0.10,       # difference threshold
    "equal_opportunity": 0.10,
    "equalized_odds": 0.10,
    "disparate_impact": 0.80,         # ratio threshold (min >= 0.8)
}


def audit_model(
    audit_id: str,
    *,
    model_gcs_path: str,
    dataset_gcs_path: str,
    sensitive_cols: list[str],
    label_col: str,
    favorable_label: int,
    user_id: str,
    domain: str = "other",
) -> None:
    """Full model audit pipeline. Runs in a BackgroundTask."""
    try:
        logger.info("Starting model audit %s", audit_id)
        repo.update_audit_status(audit_id, "running", 0.05)

        # 1. Download model + dataset
        model_path = download_to_tmpfile(model_gcs_path)
        dataset_path = download_to_tmpfile(dataset_gcs_path)

        model = joblib.load(model_path)
        df = read_tabular(dataset_path)

        model_path.unlink(missing_ok=True)
        dataset_path.unlink(missing_ok=True)

        if label_col not in df.columns:
            raise ValueError(f"Label column '{label_col}' not found in dataset")

        y_true = df[label_col].values
        X = df.drop(columns=[label_col])

        # Remove sensitive cols from feature matrix for prediction (if present)
        non_sensitive_X = X.drop(columns=[c for c in sensitive_cols if c in X.columns], errors="ignore")

        y_pred = model.predict(non_sensitive_X)
        has_proba = hasattr(model, "predict_proba")
        y_pred_proba = model.predict_proba(non_sensitive_X)[:, 1] if has_proba else None

        repo.update_audit_status(audit_id, "running", 0.25)

        # 2. Per-sensitive-col fairness metrics
        metrics_out: dict = {}
        for sc in sensitive_cols:
            if sc not in df.columns:
                continue
            sensitive = df[sc].astype(str)

            dp = demographic_parity(y_pred, sensitive)
            eo = equal_opportunity(y_true, y_pred, sensitive, favorable_label)
            eq = equalized_odds(y_true, y_pred, sensitive, favorable_label)
            di = disparate_impact_ratio(y_pred, sensitive, favorable_label)

            metrics_out[sc] = {
                "demographic_parity": {
                    **dp,
                    "threshold": THRESHOLDS["demographic_parity"],
                    "passed": dp["difference"] <= THRESHOLDS["demographic_parity"],
                },
                "equal_opportunity": {
                    **eo,
                    "threshold": THRESHOLDS["equal_opportunity"],
                    "passed": eo["difference"] <= THRESHOLDS["equal_opportunity"],
                },
                "equalized_odds": {
                    **eq,
                    "threshold": THRESHOLDS["equalized_odds"],
                    "passed": eq["tpr_difference"] <= THRESHOLDS["equalized_odds"],
                },
                "disparate_impact": {
                    **di,
                    "threshold": THRESHOLDS["disparate_impact"],
                    "passed": di["ratio"] >= THRESHOLDS["disparate_impact"],
                },
            }

        repo.update_audit_status(audit_id, "running", 0.50)

        # 3. Intersectional matrix (up to 2 sensitive cols)
        intersectional = _compute_intersectional(df, y_pred, sensitive_cols[:2], label_col, favorable_label)
        repo.update_audit_status(audit_id, "running", 0.65)

        # 4. SHAP
        try:
            shap_summary = global_and_per_group(model, non_sensitive_X, df, sensitive_cols[:1])
        except Exception as exc:
            logger.warning("SHAP failed for audit %s: %s", audit_id, exc)
            shap_summary = []

        repo.update_audit_status(audit_id, "running", 0.80)

        # 5. Overall risk score (uses first sensitive col's metrics)
        first_sc_metrics = metrics_out.get(sensitive_cols[0], {}) if sensitive_cols else {}
        risk_metrics_flat = {
            "disparate_impact": first_sc_metrics.get("disparate_impact", {}),
            "equal_opportunity": first_sc_metrics.get("equal_opportunity", {}),
            "equalized_odds": first_sc_metrics.get("equalized_odds", {}),
            "demographic_parity": first_sc_metrics.get("demographic_parity", {}),
        }
        risk_score = overall_risk_score(risk_metrics_flat)
        accuracy = float(accuracy_score(y_true, y_pred))

        result = {
            "overallRiskScore": risk_score,
            "accuracy": accuracy,
            "metrics": metrics_out,
            "intersectional": intersectional,
            "shapSummary": shap_summary,
            "sensitiveCols": sensitive_cols,
            "modelName": type(model).__name__,
            "modelFramework": "sklearn",
        }

        # 6. Gemini narration
        try:
            result["geminiSummary"] = narrate_model_audit(result, domain)
        except Exception as exc:
            logger.warning("Gemini audit narration failed: %s", exc)
            result["geminiSummary"] = "Explanation unavailable."

        repo.update_audit_status(audit_id, "completed", 1.0, results=_json_safe(result))
        logger.info("Audit complete: %s  risk_score=%d", audit_id, risk_score)

    except Exception as exc:
        logger.exception("Model audit failed for %s: %s", audit_id, exc)
        repo.update_audit_status(audit_id, "failed", 0.0, error=str(exc))


def _compute_intersectional(
    df: pd.DataFrame,
    y_pred: np.ndarray,
    sensitive_cols: list[str],
    label_col: str,
    favorable_label: int,
) -> dict:
    """Compute selection rate for each combination of sensitive attribute groups."""
    if len(sensitive_cols) < 2:
        return {}

    col_a, col_b = sensitive_cols[0], sensitive_cols[1]
    if col_a not in df.columns or col_b not in df.columns:
        return {}

    result: dict = {}
    for val_a in df[col_a].unique():
        result[str(val_a)] = {}
        for val_b in df[col_b].unique():
            mask = (df[col_a] == val_a) & (df[col_b] == val_b)
            count = int(mask.sum())
            if count == 0:
                continue
            sel_rate = float((y_pred[mask] == favorable_label).mean())
            result[str(val_a)][str(val_b)] = {"selectionRate": sel_rate, "count": count}

    # Compute DI ratio relative to max cell
    all_rates = [
        cell["selectionRate"]
        for row in result.values()
        for cell in row.values()
        if "selectionRate" in cell
    ]
    if all_rates:
        max_rate = max(all_rates)
        for val_a_dict in result.values():
            for cell in val_a_dict.values():
                cell["diRatio"] = float(cell["selectionRate"] / max_rate) if max_rate > 0 else 0.0

    return result


def _json_safe(obj):
    """Recursively convert numpy types."""
    if isinstance(obj, dict):
        return {k: _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return None if (np.isnan(obj) or np.isinf(obj)) else float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    return obj
