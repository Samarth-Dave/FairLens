"""
Fairness metric formulas — thin wrappers for readability.
All return dicts suitable for JSON serialisation.
Uses Fairlearn's MetricFrame where possible.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from fairlearn.metrics import MetricFrame, selection_rate, true_positive_rate, false_positive_rate


def demographic_parity(
    y_pred: np.ndarray,
    sensitive: pd.Series,
) -> dict:
    """
    Demographic Parity.
    Returns difference (max - min selection rate) and ratio (min / max).
    """
    mf = MetricFrame(
        metrics=selection_rate,
        y_true=y_pred,  # MetricFrame needs y_true; pass pred as both
        y_pred=y_pred,
        sensitive_features=sensitive,
    )
    by_group = {str(k): float(v) for k, v in mf.by_groups.items()}
    vals = list(by_group.values())
    max_val = max(vals) if vals else 0.0
    min_val = min(vals) if vals else 0.0
    diff = float(max_val - min_val)
    ratio = float(min_val / max_val) if max_val > 0 else 0.0
    return {"difference": diff, "ratio": ratio, "by_group": by_group}


def equal_opportunity(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    sensitive: pd.Series,
    favorable_label: int = 1,
) -> dict:
    """
    Equal Opportunity — equal True Positive Rate across groups.
    """
    mf = MetricFrame(
        metrics=true_positive_rate,
        y_true=y_true,
        y_pred=y_pred,
        sensitive_features=sensitive,
    )
    by_group = {str(k): float(v) for k, v in mf.by_groups.items()}
    vals = [v for v in by_group.values() if not np.isnan(v)]
    diff = float(max(vals) - min(vals)) if len(vals) >= 2 else 0.0
    return {"difference": diff, "by_group": by_group}


def equalized_odds(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    sensitive: pd.Series,
    favorable_label: int = 1,
) -> dict:
    """
    Equalized Odds — equal TPR and FPR across groups.
    """
    mf_tpr = MetricFrame(
        metrics=true_positive_rate,
        y_true=y_true,
        y_pred=y_pred,
        sensitive_features=sensitive,
    )
    mf_fpr = MetricFrame(
        metrics=false_positive_rate,
        y_true=y_true,
        y_pred=y_pred,
        sensitive_features=sensitive,
    )
    tpr_by_group = {str(k): float(v) for k, v in mf_tpr.by_groups.items()}
    fpr_by_group = {str(k): float(v) for k, v in mf_fpr.by_groups.items()}
    tpr_vals = [v for v in tpr_by_group.values() if not np.isnan(v)]
    fpr_vals = [v for v in fpr_by_group.values() if not np.isnan(v)]
    tpr_diff = float(max(tpr_vals) - min(tpr_vals)) if len(tpr_vals) >= 2 else 0.0
    fpr_diff = float(max(fpr_vals) - min(fpr_vals)) if len(fpr_vals) >= 2 else 0.0
    return {
        "tpr_difference": tpr_diff,
        "fpr_difference": fpr_diff,
        "by_group": {g: {"tpr": tpr_by_group.get(g, 0.0), "fpr": fpr_by_group.get(g, 0.0)} for g in tpr_by_group},
    }


def disparate_impact_ratio(
    y_pred: np.ndarray,
    sensitive: pd.Series,
    favorable_label: int = 1,
) -> dict:
    """
    Disparate Impact Ratio — 4/5ths rule.
    Returns ratio of least-selected group to most-selected.
    """
    rates: dict[str, float] = {}
    for g in sensitive.unique():
        mask = sensitive == g
        total = int(mask.sum())
        if total == 0:
            rates[str(g)] = 0.0
        else:
            rates[str(g)] = float((y_pred[mask] == favorable_label).sum() / total)

    if not rates:
        return {"ratio": 0.0, "pass_four_fifths": False, "reference_group": "", "by_group_rate": {}}

    reference = max(rates, key=lambda k: rates[k])
    ref_rate = rates[reference]
    ratios = {g: float(r / ref_rate) if ref_rate > 0 else 0.0 for g, r in rates.items()}
    min_ratio = min(ratios.values())
    return {
        "ratio": min_ratio,
        "pass_four_fifths": min_ratio >= 0.8,
        "reference_group": reference,
        "by_group_rate": rates,
        "by_group_ratio": ratios,
    }


def overall_risk_score(metrics: dict) -> int:
    """
    Composite risk score 0-100 for dashboard display.
    ≥60: HIGH, 30-59: MEDIUM, <30: LOW
    """
    score = 0
    di = metrics.get("disparate_impact", {})
    if di.get("ratio", 1.0) < 0.8:
        score += 40
    eo = metrics.get("equal_opportunity", {})
    if abs(eo.get("difference", 0.0)) > 0.1:
        score += 20
    eqodds = metrics.get("equalized_odds", {})
    if abs(eqodds.get("tpr_difference", 0.0)) > 0.1:
        score += 20
    dp = metrics.get("demographic_parity", {})
    if abs(dp.get("difference", 0.0)) > 0.1:
        score += 10
    return min(100, score)
