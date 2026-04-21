"""
SHAP explainer — global feature importance and per-group deltas.
Samples to 1,000 rows for performance (noted in UI per SRS §Appendix C).
"""
from __future__ import annotations

import logging

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

SHAP_SAMPLE_SIZE = 1_000


def global_and_per_group(
    model,
    X: pd.DataFrame,
    df_full: pd.DataFrame,
    sensitive_cols: list[str],
) -> list[dict]:
    """
    Compute global SHAP values and per-group importance deltas.

    Returns a list sorted by mean |SHAP|, each element:
        {feature, meanAbsShap, perGroupDelta: {group: delta}}
    """
    try:
        import shap  # lazy import — heavy library

        # Sample for performance
        n = min(SHAP_SAMPLE_SIZE, len(X))
        sample_idx = np.random.choice(len(X), size=n, replace=False)
        X_sample = X.iloc[sample_idx].reset_index(drop=True)

        explainer = shap.Explainer(model, X_sample)
        shap_values = explainer(X_sample, check_additivity=False)

        # Global importance
        vals = np.abs(shap_values.values)
        if vals.ndim == 3:
            vals = vals[:, :, 1]  # for multi-output, take positive class
        mean_abs = vals.mean(axis=0)

        # Per-group deltas
        per_group_delta: dict[str, dict[str, float]] = {f: {} for f in X.columns}
        for sc in sensitive_cols:
            if sc not in df_full.columns:
                continue
            sensitive_sampled = df_full[sc].iloc[sample_idx].reset_index(drop=True)
            global_mean = mean_abs.copy()
            for g in sensitive_sampled.unique():
                mask = sensitive_sampled == g
                group_vals = vals[mask.values]
                if len(group_vals) == 0:
                    continue
                group_mean = group_vals.mean(axis=0)
                for i, feat in enumerate(X.columns):
                    delta = float(group_mean[i] - global_mean[i])
                    per_group_delta[feat][str(g)] = delta

        result = []
        for i, feat in enumerate(X.columns):
            result.append({
                "feature": feat,
                "meanAbsShap": float(mean_abs[i]),
                "perGroupDelta": per_group_delta.get(feat, {}),
            })

        result.sort(key=lambda x: x["meanAbsShap"], reverse=True)
        return result[:20]  # top 20 features

    except Exception as exc:
        logger.warning("SHAP computation failed: %s", exc)
        return []
