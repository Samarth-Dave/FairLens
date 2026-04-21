"""
Gemini-powered narrative explanations — all human-readable text generation lives here.
Prompts come from utils/prompts.py.
"""
from __future__ import annotations

import logging

from app.core.gemini import GeminiClient
from app.utils import prompts

logger = logging.getLogger(__name__)

_client: GeminiClient | None = None


def _gemini() -> GeminiClient:
    global _client
    if _client is None:
        _client = GeminiClient()
    return _client


def narrate_dataset_scan(scan_result: dict, domain: str) -> str:
    """2-paragraph summary of full dataset scan results."""
    rep = scan_result.get("representation", {})
    rep_summary_parts = []
    for col, groups in rep.items():
        if groups:
            top = sorted(groups, key=lambda x: x.get("pct", 0), reverse=True)
            rep_summary_parts.append(f"{col}: {top[0].get('group', '?')} = {top[0].get('pct', 0):.0%}")
    rep_summary = "; ".join(rep_summary_parts[:3]) or "no significant gaps found"

    sensitive_list = [e["column"] for e in scan_result.get("sensitivityMap", []) if e.get("isSensitive")]
    high_proxies = [p["feature"] for p in scan_result.get("proxies", []) if p.get("riskLevel") == "HIGH"]
    medium_proxies = [p["feature"] for p in scan_result.get("proxies", []) if p.get("riskLevel") == "MEDIUM"]
    label_bias = scan_result.get("labelBias") or {}
    di_ratio = label_bias.get("min_ratio", 1.0)
    passfail = "PASS" if di_ratio >= 0.8 else "FAIL"

    prompt = prompts.DATASET_SCAN_NARRATIVE.format(
        row_count=scan_result.get("rowCount", "?"),
        col_count=scan_result.get("colCount", "?"),
        sensitive_list=", ".join(sensitive_list) or "none detected",
        high_proxies=", ".join(high_proxies) or "none",
        medium_proxies=", ".join(medium_proxies) or "none",
        di_ratio=di_ratio,
        passfail=passfail,
        rep_summary=rep_summary,
        domain=domain,
    )
    return _gemini().generate(prompt, max_output_tokens=600)


def narrate_proxy_feature(feature: str, sensitive: str, v_stat: float, stat_type: str, domain: str, risk_level: str) -> str:
    """One-paragraph explanation of a proxy feature finding."""
    prompt = prompts.PROXY_NARRATIVE.format(
        feature=feature,
        stat_value=v_stat,
        stat_type=stat_type,
        sensitive_attr=sensitive,
        domain=domain,
        risk_level=risk_level,
    )
    return _gemini().generate(prompt, max_output_tokens=300)


def narrate_model_audit(audit_result: dict, domain: str) -> str:
    """2-paragraph model audit summary."""
    metrics = audit_result.get("metrics", {})
    di = metrics.get("disparate_impact", {})
    eo = metrics.get("equal_opportunity", {})
    eq = metrics.get("equalized_odds", {})
    dp = metrics.get("demographic_parity", {})

    di_ratio = di.get("ratio", 0.0)
    eo_diff = eo.get("difference", 0.0)
    tpr_gap = eq.get("tpr_difference", 0.0)
    fpr_gap = eq.get("fpr_difference", 0.0)
    dp_diff = dp.get("difference", 0.0)

    # Find worst-affected group
    by_group_rates = di.get("by_group_rate", {})
    ref_group = di.get("reference_group", "")
    ref_rate = by_group_rates.get(ref_group, 0.0)
    worst_group = min(by_group_rates, key=lambda k: by_group_rates[k]) if by_group_rates else "unknown"
    worst_rate = by_group_rates.get(worst_group, 0.0)

    shap = audit_result.get("shapSummary", [])
    top_shap = shap[0]["feature"] if shap else "unknown"

    prompt = prompts.MODEL_AUDIT_NARRATIVE.format(
        model_name=audit_result.get("modelName", "sklearn model"),
        model_framework=audit_result.get("modelFramework", "sklearn"),
        sensitive_attrs=", ".join(audit_result.get("sensitiveCols", [])),
        di_ratio=di_ratio,
        di_pass="PASS" if di_ratio >= 0.8 else "FAIL",
        eo_diff=eo_diff,
        eo_pass="PASS" if abs(eo_diff) <= 0.1 else "FAIL",
        tpr_gap=tpr_gap,
        fpr_gap=fpr_gap,
        dp_diff=dp_diff,
        worst_group=worst_group,
        worst_rate=worst_rate,
        ref_rate=ref_rate,
        top_shap_feature=top_shap,
        domain=domain,
    )
    return _gemini().generate(prompt, max_output_tokens=600)


def narrate_metric(metric_name: str, value: float, threshold: float, group_details: dict, pass_fail: bool) -> str:
    """Short 2-3 sentence explanation of a single metric result."""
    group_str = "\n".join(f"  {g}: {v:.4f}" for g, v in group_details.items())
    prompt = prompts.METRIC_NARRATIVE.format(
        metric_name=metric_name,
        value=value,
        threshold=threshold,
        pass_fail=pass_fail,
        group_details=group_str,
    )
    return _gemini().generate(prompt, max_output_tokens=200)


def narrate_mitigation_result(before: dict, after: dict, algorithm: str) -> str:
    """One-paragraph mitigation result summary."""
    di_before = before.get("disparate_impact", {}).get("ratio", 0.0)
    di_after = after.get("disparate_impact", {}).get("ratio", 0.0)
    eo_before = before.get("equal_opportunity", {}).get("difference", 0.0)
    eo_after = after.get("equal_opportunity", {}).get("difference", 0.0)
    acc_before = before.get("accuracy", 0.0)
    acc_after = after.get("accuracy", 0.0)

    prompt = prompts.MITIGATION_NARRATIVE.format(
        algorithm=algorithm,
        di_before=di_before,
        di_after=di_after,
        eo_before=eo_before,
        eo_after=eo_after,
        acc_before=acc_before,
        acc_after=acc_after,
    )
    return _gemini().generate(prompt, max_output_tokens=300)


def narrate_llm_audit(differential: dict, template: str, domain: str) -> str:
    """2-paragraph LLM audit narrative."""
    groups = differential.get("byGroup", {})
    table_lines = []
    for g, m in groups.items():
        sentiment = m.get("sentiment", 0.0)
        length = m.get("length", 0)
        agency = m.get("agencyFreq", 0.0)
        table_lines.append(f"  {g}: sentiment={sentiment:.3f}, length={length}, agency={agency:.3f}")

    composite = differential.get("compositeScore", 0.0)
    deltas = differential.get("deltas", {})
    max_delta_group = max(deltas, key=lambda k: abs(deltas[k].get("sentiment_delta", 0)), default="")
    max_delta_desc = f"{max_delta_group}: {deltas.get(max_delta_group, {}).get('sentiment_delta', 0):.3f} sentiment delta" if max_delta_group else "no significant delta found"

    prompt = prompts.LLM_AUDIT_NARRATIVE.format(
        template_name=template,
        group_metrics_table="\n".join(table_lines),
        reference_group="white_male",
        max_delta_description=max_delta_desc,
        composite_score=composite,
        domain=domain,
    )
    return _gemini().generate(prompt, max_output_tokens=500)
