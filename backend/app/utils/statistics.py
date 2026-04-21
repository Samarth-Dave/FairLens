"""
Pure statistical helpers — no side effects, no IO.

All functions operate on pandas Series / numpy arrays and return
Python floats or dicts suitable for JSON serialisation.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, f_oneway
from sklearn.feature_selection import mutual_info_classif


# ── Cramér's V (bias-corrected Bergsma 2013) ──────────────────────────────────
def cramers_v(x: pd.Series, y: pd.Series) -> float:
    """
    Measure of association between two categorical variables.
    Range [0, 1].  0 = no association, 1 = perfect association.
    """
    confusion = pd.crosstab(x, y)
    chi2, _, _, _ = chi2_contingency(confusion)
    n = confusion.values.sum()
    if n == 0:
        return 0.0
    phi2 = chi2 / n
    r, k = confusion.shape
    # Bergsma bias correction
    phi2_corr = max(0.0, phi2 - ((k - 1) * (r - 1)) / (n - 1))
    r_corr = r - ((r - 1) ** 2) / (n - 1)
    k_corr = k - ((k - 1) ** 2) / (n - 1)
    denom = min(k_corr - 1, r_corr - 1)
    return float(np.sqrt(phi2_corr / denom)) if denom > 0 else 0.0


# ── Eta-squared (continuous X vs categorical S) ───────────────────────────────
def eta_squared(continuous: pd.Series, categorical: pd.Series) -> float:
    """
    Effect size for one-way ANOVA.
    Range [0, 1].  0 = no effect, 1 = all variance explained by group.
    """
    groups = [
        continuous[categorical == g].dropna()
        for g in categorical.dropna().unique()
    ]
    groups = [g for g in groups if len(g) > 1]
    if len(groups) < 2:
        return 0.0
    all_vals = np.concatenate(groups)
    grand_mean = all_vals.mean()
    ss_total = ((all_vals - grand_mean) ** 2).sum()
    ss_between = sum(len(g) * (g.mean() - grand_mean) ** 2 for g in groups)
    return float(ss_between / ss_total) if ss_total > 0 else 0.0


# ── Chi-squared test ──────────────────────────────────────────────────────────
def chi_squared_test(x: pd.Series, y: pd.Series) -> tuple[float, float]:
    """Return (chi2_stat, p_value) for a contingency table."""
    confusion = pd.crosstab(x, y)
    chi2, p, _, _ = chi2_contingency(confusion)
    return float(chi2), float(p)


# ── Mutual information ────────────────────────────────────────────────────────
def mutual_information(x: pd.Series, y: pd.Series) -> float:
    """
    Mutual information between feature x and categorical target y.
    Wraps sklearn; works for continuous x.
    """
    x_arr = x.fillna(0).values.reshape(-1, 1)
    y_arr = y.astype("category").cat.codes.values
    mi = mutual_info_classif(x_arr, y_arr, random_state=42)
    return float(mi[0])


# ── Population Stability Index (Post-MVP stub) ────────────────────────────────
def psi(baseline: np.ndarray, current: np.ndarray, buckets: int = 10) -> float:  # noqa: ARG001
    """(Post-MVP) Population Stability Index. Returns 0.0 as stub."""
    return 0.0


# ── Jensen-Shannon divergence (Post-MVP stub) ─────────────────────────────────
def jensen_shannon(p: np.ndarray, q: np.ndarray) -> float:  # noqa: ARG001
    """(Post-MVP) Jensen-Shannon divergence. Returns 0.0 as stub."""
    return 0.0
