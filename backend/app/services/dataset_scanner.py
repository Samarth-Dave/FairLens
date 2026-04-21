"""
Dataset scanner — flagship service.

Pipeline: download CSV → sensitivity detection → representation → label bias → proxy detection → Gemini narration → Firestore update.
Designed to run as a FastAPI BackgroundTask.
"""
from __future__ import annotations

import json
import logging
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd
import numpy as np

from app.core.gemini import GeminiClient
from app.core.storage import download_to_tmpfile
from app.services import firestore_repo as repo
from app.services.explainer import narrate_dataset_scan, narrate_proxy_feature
from app.utils.file_parsing import read_tabular, validate_dataframe
from app.utils.sensitive_lexicon import SENSITIVE_COLUMN_NAMES, SENSITIVE_VALUE_PATTERNS
from app.utils.statistics import cramers_v, eta_squared, mutual_information
from app.utils import prompts

logger = logging.getLogger(__name__)
_gemini: GeminiClient | None = None


def _get_gemini() -> GeminiClient:
    global _gemini
    if _gemini is None:
        _gemini = GeminiClient()
    return _gemini


def scan_dataset(dataset_id: str, gcs_path: str, user_id: str, domain: str = "other") -> None:
    """
    Full scan pipeline. Writes results to Firestore datasets/{dataset_id}.
    Intended to be invoked from a BackgroundTask.
    """
    try:
        logger.info("Starting scan for dataset %s", dataset_id)
        repo.update_dataset_status(dataset_id, "scanning", 0.05)

        # 1. Download + load
        tmp_path = download_to_tmpfile(gcs_path)
        df = read_tabular(tmp_path)
        tmp_path.unlink(missing_ok=True)

        warnings = validate_dataframe(df)
        if warnings:
            logger.info("Dataset warnings for %s: %s", dataset_id, warnings)

        repo.update_dataset_status(dataset_id, "scanning", 0.15, extra={
            "rowCount": len(df),
            "columns": [{"name": c, "dtype": str(df[c].dtype)} for c in df.columns],
        })

        # 2. Sensitive attribute detection
        sensitivity_map = detect_sensitive_attributes(df, domain)
        sensitive_cols = [e["column"] for e in sensitivity_map if e["isSensitive"]]
        repo.update_dataset_status(dataset_id, "scanning", 0.30)

        # 3. Representation analysis
        representation = compute_representation(df, sensitive_cols)
        repo.update_dataset_status(dataset_id, "scanning", 0.45)

        # 4. Label bias — try to infer label column
        dataset_doc = repo.get_dataset(dataset_id, user_id) or {}
        label_col = dataset_doc.get("labelCol") or _guess_label_col(df)
        label_bias = None
        if label_col and label_col in df.columns:
            favorable = dataset_doc.get("favorableLabel", 1)
            label_bias = compute_label_bias(df, sensitive_cols, label_col, favorable)
        repo.update_dataset_status(dataset_id, "scanning", 0.60)

        # 5. Proxy feature detection
        proxies = compute_proxy_scores(df, sensitive_cols, domain)
        repo.update_dataset_status(dataset_id, "scanning", 0.80)

        # 6. Gemini narration
        scan_result = {
            "sensitivityMap": sensitivity_map,
            "representation": representation,
            "labelBias": label_bias,
            "proxies": proxies,
            "rowCount": len(df),
            "colCount": len(df.columns),
        }
        try:
            gemini_summary = narrate_dataset_scan(scan_result, domain)
        except Exception as exc:
            logger.warning("Gemini narration failed for %s: %s", dataset_id, exc)
            gemini_summary = "Gemini explanation unavailable — check API key configuration."

        scan_result["geminiSummary"] = gemini_summary

        # 7. Write final results
        repo.update_dataset_status(
            dataset_id,
            status="scanned",
            progress=1.0,
            results=_make_serializable(scan_result),
        )
        logger.info("Scan complete for dataset %s", dataset_id)

    except Exception as exc:
        logger.exception("Scan failed for dataset %s: %s", dataset_id, exc)
        repo.update_dataset_status(dataset_id, "failed", 0.0, error=str(exc))


# ── Sensitive Attribute Detection ─────────────────────────────────────────────

def detect_sensitive_attributes(df: pd.DataFrame, domain: str = "other") -> list[dict]:
    results: dict[str, dict] = {}

    for col in df.columns:
        name = col.lower().strip()

        # 1. Lexicon match
        for category, terms in SENSITIVE_COLUMN_NAMES.items():
            if any(term in name for term in terms):
                results[col] = {
                    "column": col,
                    "isSensitive": True,
                    "category": category,
                    "confidence": 0.95,
                    "source": "lexicon",
                }
                break
        else:
            # 2. Value pattern match
            try:
                unique_vals = {str(v).lower().strip() for v in df[col].dropna().unique()}
                matched_cat = None
                for cat, pattern_set in SENSITIVE_VALUE_PATTERNS.items():
                    if unique_vals and unique_vals.issubset(pattern_set) and 2 <= len(unique_vals) <= 10:
                        matched_cat = cat
                        break
                if matched_cat:
                    results[col] = {
                        "column": col,
                        "isSensitive": True,
                        "category": matched_cat,
                        "confidence": 0.85,
                        "source": "value_pattern",
                    }
            except Exception:
                pass

    # 3. Ambiguous columns → Gemini
    tagged = set(results.keys())
    ambiguous = [c for c in df.columns if c not in tagged]

    if ambiguous:
        col_samples = []
        for c in ambiguous[:30]:  # cap at 30 to stay within token budget
            try:
                samples = df[c].dropna().astype(str).head(5).tolist()
            except Exception:
                samples = []
            col_samples.append({"name": c, "samples": samples})

        try:
            gemini = _get_gemini()
            prompt = prompts.SENSITIVE_ATTR_DETECTION.format(
                domain=domain,
                columns_json=json.dumps(col_samples, ensure_ascii=False),
            )
            raw = gemini.generate(prompt, max_output_tokens=1500, temperature=0.1)
            gemini_results = _parse_json_response(raw)
            if isinstance(gemini_results, list):
                for entry in gemini_results:
                    col = entry.get("column", "")
                    if col in df.columns and col not in results:
                        results[col] = {
                            "column": col,
                            "isSensitive": bool(entry.get("is_sensitive", False)),
                            "category": entry.get("category"),
                            "confidence": float(entry.get("confidence", 0.5)),
                            "source": "gemini",
                        }
        except Exception as exc:
            logger.warning("Gemini sensitivity detection failed: %s", exc)

    # Mark remaining unseen columns as not sensitive
    for col in df.columns:
        if col not in results:
            results[col] = {
                "column": col,
                "isSensitive": False,
                "category": None,
                "confidence": 0.5,
                "source": "default",
            }

    return list(results.values())


# ── Representation Analysis ───────────────────────────────────────────────────

def compute_representation(df: pd.DataFrame, sensitive_cols: list[str]) -> dict:
    rep = {}
    for col in sensitive_cols:
        if col not in df.columns:
            continue
        vc = df[col].value_counts(dropna=False)
        total = len(df)
        rep[col] = [
            {"group": str(g), "count": int(c), "pct": float(c / total)}
            for g, c in vc.items()
        ]
    return rep


# ── Label Bias ────────────────────────────────────────────────────────────────

def compute_label_bias(df: pd.DataFrame, sensitive_cols: list[str], label_col: str, favorable_label: Any) -> dict:
    if not sensitive_cols:
        return None  # type: ignore[return-value]

    col = sensitive_cols[0]
    if col not in df.columns or label_col not in df.columns:
        return None  # type: ignore[return-value]

    try:
        fav = int(favorable_label) if str(favorable_label).isdigit() else favorable_label
        rates: dict[str, float] = {}
        for g in df[col].unique():
            mask = df[col] == g
            subset = df[mask]
            rate = float((subset[label_col] == fav).mean())
            rates[str(g)] = rate

        ref = max(rates, key=lambda k: rates[k])
        ref_rate = rates[ref]
        ratios = {g: float(r / ref_rate) if ref_rate > 0 else 0.0 for g, r in rates.items()}
        min_ratio = min(ratios.values())

        return {
            "reference": ref,
            "rates": rates,
            "ratios": ratios,
            "min_ratio": min_ratio,
            "passFourFifths": min_ratio >= 0.8,
        }
    except Exception as exc:
        logger.warning("Label bias computation error: %s", exc)
        return None  # type: ignore[return-value]


# ── Proxy Feature Detection ───────────────────────────────────────────────────

def compute_proxy_scores(df: pd.DataFrame, sensitive_cols: list[str], domain: str = "other") -> list[dict]:
    proxies: list[dict] = []
    if not sensitive_cols:
        return proxies

    candidate_cols = [c for c in df.columns if c not in sensitive_cols]
    gemini = _get_gemini()

    for sensitive_col in sensitive_cols:
        s = df[sensitive_col].dropna().astype(str)
        if len(s.unique()) < 2:
            continue

        for feat in candidate_cols:
            if feat not in df.columns:
                continue

            try:
                x = df[feat].dropna()
                aligned_s = s.loc[x.index]

                # Determine dtype path
                n_unique = x.nunique()
                if x.dtype == "object" or n_unique <= 20:
                    # Categorical × categorical → Cramér's V
                    x_str = x.astype(str)
                    stat = cramers_v(x_str, aligned_s)
                    stat_type = "cramers_v"
                else:
                    # Continuous × categorical → eta²
                    try:
                        x_num = pd.to_numeric(x, errors="coerce").dropna()
                        aligned_s = aligned_s.loc[x_num.index]
                        stat = eta_squared(x_num, aligned_s)
                        stat_type = "eta_squared"
                    except Exception:
                        continue

                # Classify risk
                if stat >= 0.5:
                    risk = "HIGH"
                elif stat >= 0.3:
                    risk = "MEDIUM"
                else:
                    continue  # LOW → skip

                # Gemini explanation
                try:
                    explanation = narrate_proxy_feature(feat, sensitive_col, stat, stat_type, domain, risk)
                except Exception:
                    explanation = f"Feature '{feat}' correlates statistically with '{sensitive_col}' (stat={stat:.3f})."

                proxies.append({
                    "feature": feat,
                    "sensitiveAttribute": sensitive_col,
                    "statistic": float(stat),
                    "statisticType": stat_type,
                    "riskLevel": risk,
                    "explanation": explanation,
                })

            except Exception as exc:
                logger.debug("Proxy check failed for %s × %s: %s", feat, sensitive_col, exc)

    # Sort by statistic desc
    proxies.sort(key=lambda p: p["statistic"], reverse=True)
    return proxies


# ── Helpers ───────────────────────────────────────────────────────────────────

def _guess_label_col(df: pd.DataFrame) -> str | None:
    """Heuristic: look for common label column names."""
    candidates = ["label", "target", "income", "outcome", "y", "class", "default", "fraud", "loan_status"]
    for c in candidates:
        for col in df.columns:
            if col.lower() == c:
                return col
    return None


def _parse_json_response(text: str) -> Any:
    """Try to extract JSON from Gemini response (may have surrounding text)."""
    import re
    text = text.strip()
    # Try direct parse first
    try:
        return json.loads(text)
    except Exception:
        pass
    # Extract JSON array
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            pass
    return []


def _make_serializable(obj: Any) -> Any:
    """Recursively convert numpy types and non-JSON-safe objects."""
    if isinstance(obj, dict):
        return {k: _make_serializable(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_make_serializable(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, float) and (np.isnan(obj) or np.isinf(obj)):
        return None
    return obj
