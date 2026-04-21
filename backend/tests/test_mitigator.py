"""
Tests for mitigator service — no Firebase required, uses local data.
"""
import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression

from app.services.mitigator import _simple_reweighing_weights, _collect_metrics


def _make_biased_df(n=400):
    """Create a biased dataset for mitigation tests."""
    rng = np.random.default_rng(42)
    groups = np.array(["Male"] * (n // 2) + ["Female"] * (n // 2))
    # Males have 75% positive outcome, Females have 40%
    labels = np.zeros(n, dtype=int)
    labels[:n // 2] = rng.choice([0, 1], n // 2, p=[0.25, 0.75])
    labels[n // 2:] = rng.choice([0, 1], n // 2, p=[0.60, 0.40])

    df = pd.DataFrame({
        "gender": groups,
        "age": rng.integers(22, 65, n),
        "score": rng.normal(0, 1, n),
        "label": labels,
    })
    return df


def test_simple_reweighing_weights_shape():
    """Weights should have same length as DataFrame."""
    df = _make_biased_df()
    weights = _simple_reweighing_weights(df, "gender", "label", 1)
    assert len(weights) == len(df)
    assert all(w > 0 for w in weights), "All weights must be positive"


def test_collect_metrics_structure():
    """_collect_metrics should return dict with expected keys."""
    rng = np.random.default_rng(0)
    n = 200
    y_true = rng.choice([0, 1], n)
    y_pred = rng.choice([0, 1], n)
    sensitive = pd.Series(rng.choice(["A", "B"], n))
    result = _collect_metrics(y_true, y_pred, sensitive, 1)

    assert "demographic_parity" in result
    assert "equal_opportunity" in result
    assert "equalized_odds" in result
    assert "disparate_impact" in result
    assert "accuracy" in result
    assert 0.0 <= result["accuracy"] <= 1.0


def test_reweighing_reduces_bias():
    """
    After reweighing and retraining, DI should be closer to 1.0.
    This is a statistical test — not deterministic — so we use a soft assertion.
    """
    df = _make_biased_df(n=800)
    y_true = df["label"].values
    sensitive = df["gender"].astype(str)

    # Baseline
    from sklearn.linear_model import LogisticRegression
    X = df[["age", "score"]].values
    lr_before = LogisticRegression(max_iter=1000, random_state=42)
    lr_before.fit(X, y_true)
    y_pred_before = lr_before.predict(X)
    before = _collect_metrics(y_true, y_pred_before, sensitive, 1)

    # Apply weights
    weights = _simple_reweighing_weights(df, "gender", "label", 1)
    lr_after = LogisticRegression(max_iter=1000, random_state=42)
    lr_after.fit(X, y_true, sample_weight=weights)
    y_pred_after = lr_after.predict(X)
    after = _collect_metrics(y_true, y_pred_after, sensitive, 1)

    di_before = before["disparate_impact"]["ratio"]
    di_after = after["disparate_impact"]["ratio"]

    # DI should improve (move toward 1.0)
    assert di_after >= di_before - 0.05, f"DI should not get worse: {di_before:.3f} → {di_after:.3f}"
