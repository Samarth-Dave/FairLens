"""
Tests for statistical helper functions — known-answer verification.
"""
import numpy as np
import pandas as pd
import pytest

from app.utils.statistics import cramers_v, eta_squared, chi_squared_test, mutual_information


def test_cramers_v_identical():
    """Identical variables should have V = 1."""
    x = pd.Series(["A", "B", "A", "B", "A", "B"] * 20)
    assert cramers_v(x, x) == pytest.approx(1.0, abs=0.01)


def test_cramers_v_independent():
    """Independent variables should have low V."""
    rng = np.random.default_rng(0)
    x = pd.Series(rng.choice(["A", "B"], 500))
    y = pd.Series(rng.choice(["X", "Y"], 500))
    v = cramers_v(x, y)
    assert v < 0.15, f"Expected low V for independent vars, got {v}"


def test_cramers_v_known():
    """Manual known-answer: perfect correlation."""
    x = pd.Series(["A"] * 50 + ["B"] * 50)
    y = pd.Series(["X"] * 50 + ["Y"] * 50)
    v = cramers_v(x, y)
    assert v == pytest.approx(1.0, abs=0.01)


def test_eta_squared_no_effect():
    """Continuous variable with no group effect → eta² ≈ 0."""
    rng = np.random.default_rng(1)
    x = pd.Series(rng.normal(0, 1, 300))
    groups = pd.Series(rng.choice(["A", "B", "C"], 300))
    eta = eta_squared(x, groups)
    assert eta < 0.10, f"Expected low eta² for random data, got {eta}"


def test_eta_squared_perfect_separation():
    """Perfectly separated groups → eta² = 1."""
    x = pd.Series([0.0] * 100 + [10.0] * 100)
    groups = pd.Series(["A"] * 100 + ["B"] * 100)
    eta = eta_squared(x, groups)
    assert eta > 0.95, f"Expected high eta² for perfect separation, got {eta}"


def test_chi_squared_returns_tuple():
    x = pd.Series(["A", "B", "A", "B", "A"])
    y = pd.Series(["X", "Y", "X", "Y", "X"])
    chi2, p = chi_squared_test(x, y)
    assert isinstance(chi2, float)
    assert 0.0 <= p <= 1.0


def test_cramers_v_empty_returns_zero():
    """Edge case: all-null series → 0."""
    x = pd.Series(dtype=str)
    y = pd.Series(dtype=str)
    # Should not raise
    v = cramers_v(x, y)
    assert v == 0.0
