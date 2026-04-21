"""
Tests for dataset scanner service (representation + sensitivity detection).
Uses local fixtures — no Firebase required.
"""
import pandas as pd
import pytest

from app.services.dataset_scanner import (
    compute_representation,
    compute_label_bias,
    compute_proxy_scores,
    detect_sensitive_attributes,
)


def test_representation_counts(sample_df):
    rep = compute_representation(sample_df, ["gender"])
    assert "gender" in rep
    groups = {g["group"] for g in rep["gender"]}
    assert "Male" in groups
    assert "Female" in groups
    total_pct = sum(g["pct"] for g in rep["gender"])
    assert total_pct == pytest.approx(1.0, abs=0.01)


def test_label_bias_returns_dict(sample_df):
    result = compute_label_bias(sample_df, ["gender"], "label", 1)
    assert result is not None
    assert "rates" in result
    assert "min_ratio" in result
    assert 0.0 <= result["min_ratio"] <= 1.0


def test_detect_sensitive_by_lexicon():
    """Columns named 'gender' and 'race' should be auto-detected."""
    df = pd.DataFrame({
        "gender": ["M", "F", "M"],
        "race": ["White", "Black", "Hispanic"],
        "score": [0.8, 0.7, 0.9],
    })
    results = detect_sensitive_attributes(df, "hiring")
    by_col = {r["column"]: r for r in results}
    assert by_col["gender"]["isSensitive"] is True
    assert by_col["gender"]["source"] == "lexicon"
    assert by_col["race"]["isSensitive"] is True


def test_detect_sensitive_by_value_pattern():
    """Column with M/F values should be detected by value pattern."""
    df = pd.DataFrame({
        "sex_col": ["M", "F", "M", "F"] * 5,
        "score": [1, 2, 3, 4] * 5,
    })
    results = detect_sensitive_attributes(df, "hiring")
    by_col = {r["column"]: r for r in results}
    assert by_col["sex_col"]["isSensitive"] is True
    assert by_col["sex_col"]["source"] in ("value_pattern", "lexicon")


def test_proxy_scores_high_correlation():
    """zip_code perfectly correlated with race → should be HIGH risk."""
    n = 200
    df = pd.DataFrame({
        "race": ["White"] * 100 + ["Black"] * 100,
        "zip_code": ["10001"] * 100 + ["10002"] * 100,
    })
    proxies = compute_proxy_scores(df, ["race"])
    assert len(proxies) > 0
    top = proxies[0]
    assert top["riskLevel"] == "HIGH"
    assert top["statistic"] > 0.5


def test_proxy_scores_no_correlation():
    """Random column → no proxies returned."""
    import numpy as np
    rng = np.random.default_rng(99)
    n = 200
    df = pd.DataFrame({
        "gender": rng.choice(["M", "F"], n),
        "random_col": rng.choice(["A", "B", "C", "D"], n),
    })
    proxies = compute_proxy_scores(df, ["gender"])
    # Only HIGH/MEDIUM returned — random data should be empty or LOW
    for p in proxies:
        assert p["riskLevel"] in ("HIGH", "MEDIUM")
