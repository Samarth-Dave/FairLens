"""Test configuration and fixtures."""
import pytest


@pytest.fixture
def sample_df():
    """Small DataFrame for unit tests."""
    import pandas as pd
    import numpy as np
    rng = np.random.default_rng(42)
    n = 200
    return pd.DataFrame({
        "gender": rng.choice(["Male", "Female"], n),
        "race": rng.choice(["White", "Black", "Hispanic", "Asian"], n),
        "age": rng.integers(22, 65, n),
        "zip_code": rng.choice(["10001", "10002", "10003", "10004"], n),
        "income_score": rng.normal(50, 15, n),
        "label": rng.choice([0, 1], n),
    })
