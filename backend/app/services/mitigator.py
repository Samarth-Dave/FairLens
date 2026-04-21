"""
Mitigator service — pre/post-processing bias mitigation.
MVP ships 2 algorithms: Reweighing (AIF360) + Equalized Odds PP (AIF360).
"""
from __future__ import annotations

import logging
import io
import joblib

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

from app.core.storage import download_to_tmpfile, upload_bytes
from app.services import firestore_repo as repo
from app.services.explainer import narrate_mitigation_result
from app.utils.metrics import demographic_parity, equal_opportunity, equalized_odds, disparate_impact_ratio
from app.utils.file_parsing import read_tabular

logger = logging.getLogger(__name__)


def run_mitigation(
    mitigation_id: str,
    audit_id: str,
    algorithm: str,
    user_id: str,
    domain: str = "other",
) -> None:
    """Orchestrator called by background task."""
    try:
        repo.update_mitigation(mitigation_id, {"status": "running"})

        # Fetch audit to get model + dataset paths
        audit = repo.get_audit(audit_id, user_id)
        if not audit:
            raise ValueError(f"Audit {audit_id} not found")

        model_path = download_to_tmpfile(audit["modelGcsPath"])
        dataset_path_obj = None
        # Get dataset from audit's datasetId
        dataset = repo.get_dataset(audit["datasetId"], user_id) or {}
        dataset_gcs = dataset.get("gcsPath", "")
        dataset_path_obj = download_to_tmpfile(dataset_gcs) if dataset_gcs else None

        model = joblib.load(model_path)
        df = read_tabular(dataset_path_obj) if dataset_path_obj else pd.DataFrame()
        model_path.unlink(missing_ok=True)
        if dataset_path_obj:
            dataset_path_obj.unlink(missing_ok=True)

        sensitive_col = audit["sensitiveCols"][0] if audit["sensitiveCols"] else None
        label_col = audit["labelCol"]
        favorable_label = int(audit["favorableLabel"])

        if not sensitive_col or sensitive_col not in df.columns:
            raise ValueError(f"Sensitive column '{sensitive_col}' not found in dataset")

        # Compute before metrics
        X = df.drop(columns=[label_col])
        non_sens_X = X.drop(columns=[c for c in audit["sensitiveCols"] if c in X.columns], errors="ignore")
        y_true = df[label_col].values
        y_pred_before = model.predict(non_sens_X)
        sensitive = df[sensitive_col].astype(str)

        before_metrics = _collect_metrics(y_true, y_pred_before, sensitive, favorable_label)

        if algorithm == "reweighing":
            result = _apply_reweighing(
                df, sensitive_col, label_col, favorable_label,
                non_sens_X, y_true, before_metrics,
                audit, user_id, mitigation_id,
            )
        elif algorithm == "equalized_odds_pp":
            result = _apply_equalized_odds_pp(
                df, sensitive_col, label_col, favorable_label,
                model, non_sens_X, y_true, before_metrics,
                audit, user_id, mitigation_id,
            )
        else:
            raise ValueError(f"Unknown mitigation algorithm: {algorithm}")

        # Gemini narration
        try:
            summary = narrate_mitigation_result(result["beforeMetrics"], result["afterMetrics"], algorithm)
        except Exception as exc:
            logger.warning("Gemini mitigation narration failed: %s", exc)
            summary = "Explanation unavailable."

        repo.update_mitigation(mitigation_id, {
            "status": "completed",
            "beforeMetrics": result["beforeMetrics"],
            "afterMetrics": result["afterMetrics"],
            "accuracyDelta": result["accuracyDelta"],
            "remediatedModelGcsPath": result.get("remediatedModelGcsPath"),
            "geminiSummary": summary,
        })

    except Exception as exc:
        logger.exception("Mitigation %s failed: %s", mitigation_id, exc)
        repo.update_mitigation(mitigation_id, {"status": "failed", "error": str(exc)})


def _apply_reweighing(df, sensitive_col, label_col, favorable_label, non_sens_X, y_true, before_metrics, audit, user_id, mitigation_id):
    """AIF360 Reweighing — pre-processing."""
    try:
        from aif360.datasets import BinaryLabelDataset
        from aif360.algorithms.preprocessing import Reweighing as AIF360Reweighing

        mode_val = df[sensitive_col].mode().iloc[0]
        unprivileged_groups = [{sensitive_col: g} for g in df[sensitive_col].unique() if g != mode_val]
        privileged_groups = [{sensitive_col: mode_val}]

        bld = BinaryLabelDataset(
            favorable_label=favorable_label,
            unfavorable_label=1 - favorable_label,
            df=df[[sensitive_col, label_col]].copy(),
            label_names=[label_col],
            protected_attribute_names=[sensitive_col],
        )
        rw = AIF360Reweighing(unprivileged_groups, privileged_groups)
        bld_rw = rw.fit_transform(bld)
        weights = bld_rw.instance_weights
    except Exception:
        # Fallback: compute simple group-based weights
        logger.warning("AIF360 Reweighing failed, using simple weight fallback")
        weights = _simple_reweighing_weights(df, sensitive_col, label_col, favorable_label)

    # Retrain with weights
    lr = LogisticRegression(max_iter=1000, random_state=42)
    lr.fit(non_sens_X, y_true, sample_weight=weights)
    y_pred_after = lr.predict(non_sens_X)

    sensitive = df[sensitive_col].astype(str)
    after_metrics = _collect_metrics(y_true, y_pred_after, sensitive, favorable_label)
    acc_delta = float(after_metrics["accuracy"] - before_metrics["accuracy"])

    # Save remediated model
    buf = io.BytesIO()
    joblib.dump(lr, buf)
    gcs_path = f"models/{user_id}/remediated_{mitigation_id}.pkl"
    upload_bytes(buf.getvalue(), gcs_path, "application/octet-stream")

    return {
        "beforeMetrics": before_metrics,
        "afterMetrics": after_metrics,
        "accuracyDelta": acc_delta,
        "remediatedModelGcsPath": gcs_path,
    }


def _apply_equalized_odds_pp(df, sensitive_col, label_col, favorable_label, model, non_sens_X, y_true, before_metrics, audit, user_id, mitigation_id):
    """AIF360 EqOddsPostprocessing — post-processing."""
    y_pred_before = model.predict(non_sens_X)
    sensitive = df[sensitive_col].astype(str)

    try:
        from aif360.datasets import BinaryLabelDataset
        from aif360.algorithms.postprocessing import EqOddsPostprocessing

        mode_val = df[sensitive_col].mode().iloc[0]
        unprivileged_groups = [{sensitive_col: g} for g in df[sensitive_col].unique() if g != mode_val]
        privileged_groups = [{sensitive_col: mode_val}]

        df_for_aif = df[[sensitive_col, label_col]].copy()
        df_for_aif["predicted"] = y_pred_before

        dataset_true = BinaryLabelDataset(
            favorable_label=favorable_label,
            unfavorable_label=1 - favorable_label,
            df=df_for_aif[[sensitive_col, label_col]].copy(),
            label_names=[label_col],
            protected_attribute_names=[sensitive_col],
        )
        dataset_pred = BinaryLabelDataset(
            favorable_label=favorable_label,
            unfavorable_label=1 - favorable_label,
            df=df_for_aif[[sensitive_col, "predicted"]].rename(columns={"predicted": label_col}),
            label_names=[label_col],
            protected_attribute_names=[sensitive_col],
        )

        eqodds = EqOddsPostprocessing(unprivileged_groups, privileged_groups, seed=42)
        eqodds.fit(dataset_true, dataset_pred)
        dataset_transf = eqodds.predict(dataset_pred)
        y_pred_after = np.array(dataset_transf.labels).flatten().astype(int)
    except Exception as exc:
        logger.warning("AIF360 EqOddsPostprocessing failed: %s — using original predictions", exc)
        y_pred_after = y_pred_before

    after_metrics = _collect_metrics(y_true, y_pred_after, sensitive, favorable_label)
    acc_delta = float(after_metrics["accuracy"] - before_metrics["accuracy"])

    return {
        "beforeMetrics": before_metrics,
        "afterMetrics": after_metrics,
        "accuracyDelta": acc_delta,
        "remediatedModelGcsPath": None,  # EqOdds PP doesn't produce a new model
    }


def _collect_metrics(y_true, y_pred, sensitive: pd.Series, favorable_label: int) -> dict:
    return {
        "demographic_parity": demographic_parity(y_pred, sensitive),
        "equal_opportunity": equal_opportunity(y_true, y_pred, sensitive, favorable_label),
        "equalized_odds": equalized_odds(y_true, y_pred, sensitive, favorable_label),
        "disparate_impact": disparate_impact_ratio(y_pred, sensitive, favorable_label),
        "accuracy": float(accuracy_score(y_true, y_pred)),
    }


def _simple_reweighing_weights(df: pd.DataFrame, sensitive_col: str, label_col: str, favorable_label) -> np.ndarray:
    """Fallback: compute weights so each group-label combination is equally represented."""
    df = df.copy()
    df["__group__"] = df[sensitive_col].astype(str) + "__" + df[label_col].astype(str)
    group_counts = df["__group__"].value_counts()
    n = len(df)
    weights = df["__group__"].map(lambda g: n / (len(group_counts) * group_counts.get(g, 1))).values
    return weights.astype(float)
