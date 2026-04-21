"""
File parsing utilities — CSV/JSON loader with validation.
"""
from __future__ import annotations

import chardet
import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


class UnsupportedFileError(Exception):
    pass


def read_tabular(path: Path) -> pd.DataFrame:
    """
    Read a CSV, TSV, or JSON file into a DataFrame.
    Handles BOM and sniffs encoding via chardet.
    Raises UnsupportedFileError for unsupported formats.
    """
    suffix = path.suffix.lower()

    if suffix in (".csv", ".tsv"):
        # Detect encoding
        with open(path, "rb") as f:
            raw = f.read(50_000)
        detected = chardet.detect(raw)
        encoding = detected.get("encoding") or "utf-8"
        sep = "\t" if suffix == ".tsv" else ","
        try:
            df = pd.read_csv(path, sep=sep, encoding=encoding, encoding_errors="replace", low_memory=False)
        except Exception as exc:
            logger.warning("CSV read failed with detected encoding %s, retrying utf-8: %s", encoding, exc)
            df = pd.read_csv(path, sep=sep, encoding="utf-8", errors="replace", low_memory=False)

    elif suffix == ".json":
        df = pd.read_json(path)

    else:
        raise UnsupportedFileError(f"Unsupported file format: {suffix}. Only CSV/TSV/JSON supported in MVP.")

    logger.info("Loaded %s — %d rows × %d cols", path.name, len(df), len(df.columns))
    return df


def validate_dataframe(df: pd.DataFrame) -> list[str]:
    """
    Return a list of data quality warnings (does not raise).
    """
    warnings: list[str] = []

    if len(df) == 0:
        warnings.append("Dataset is empty.")
        return warnings

    for col in df.columns:
        null_pct = df[col].isnull().mean()
        if null_pct == 1.0:
            warnings.append(f"Column '{col}' is entirely null.")
        elif null_pct > 0.9:
            warnings.append(f"Column '{col}' has {null_pct:.0%} missing values.")

    dup_pct = df.duplicated().mean()
    if dup_pct > 0.05:
        warnings.append(f"{dup_pct:.0%} of rows are exact duplicates.")

    if len(df.columns) == 0:
        warnings.append("Dataset has no columns.")

    return warnings
