"""
Tests for model auditor — fairness metrics correctness.
"""
import numpy as np
import pandas as pd
import pytest

from app.utils.metrics import (
    demographic_parity,
    equal_opportunity,
    equalized_odds,
    disparate_impact_ratio,
    overall_risk_score,
)


def _make_biased_data(n=400, bias=0.6):
    """Create data where 'A' gets favorable outcome 80% vs 'B' gets 48%."""
    groups = np.array(["A"] * (n // 2) + ["B"] * (n // 2))
    y_true = np.ones(n, dtype=int)
    y_pred = np.zeros(n, dtype=int)
    # A: 80% favorable
    y_pred[:n // 2] = (np.random.default_rng(0).random(n // 2) < 0.8).astype(int)
    # B: 48% favorable (DI = 0.60)
    y_pred[n // 2:] = (np.random.default_rng(1).random(n // 2) < 0.48).astype(int)
    return y_true, y_pred, pd.Series(groups)


def test_disparate_impact_fails_four_fifths():
    y_true, y_pred, sensitive = _make_biased_data()
    result = disparate_impact_ratio(y_pred, sensitive)
    assert result["ratio"] < 0.8, "Expected DI < 0.8 for biased data"
    assert result["pass_four_fifths"] is False


def test_demographic_parity_difference():
    y_true, y_pred, sensitive = _make_biased_data()
    result = demographic_parity(y_pred, sensitive)
    assert "difference" in result
    assert result["difference"] > 0.1


def test_equal_opportunity_difference():
    y_true, y_pred, sensitive = _make_biased_data()
    result = equal_opportunity(y_true, y_pred, sensitive)
    assert "difference" in result


def test_equalized_odds_has_tpr_fpr():
    y_true, y_pred, sensitive = _make_biased_data()
    result = equalized_odds(y_true, y_pred, sensitive)
    assert "tpr_difference" in result
    assert "fpr_difference" in result


def test_overall_risk_score_high_for_biased():
    y_true, y_pred, sensitive = _make_biased_data()
    metrics = {
        "disparate_impact": disparate_impact_ratio(y_pred, sensitive),
        "equal_opportunity": equal_opportunity(y_true, y_pred, sensitive),
        "equalized_odds": equalized_odds(y_true, y_pred, sensitive),
        "demographic_parity": demographic_parity(y_pred, sensitive),
    }
    score = overall_risk_score(metrics)
    assert score >= 30, f"Expected high risk score for biased data, got {score}"


def test_disparate_impact_perfect_fairness():
    n = 200
    y_pred = np.ones(n, dtype=int)
    sensitive = pd.Series(["A"] * 100 + ["B"] * 100)
    result = disparate_impact_ratio(y_pred, sensitive)
    assert result["ratio"] == pytest.approx(1.0, abs=0.01)
    assert result["pass_four_fifths"] is True
