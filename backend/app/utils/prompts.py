"""
Gemini prompt templates — all prompts as module-level constants.

CRITICAL: Never include raw PII or dataset rows in prompts.
Only aggregated statistics, column names, and limited sample values.

Every prompt ends with a format instruction so Gemini output is predictable.
"""

# ── §11.1 Sensitive Attribute Detection ───────────────────────────────────────
SENSITIVE_ATTR_DETECTION = """You are auditing a dataset for AI fairness. For each column below,
determine whether it represents a protected/sensitive demographic attribute.

Domain context: {domain}

Columns to evaluate:
{columns_json}

A column is sensitive if it encodes: gender, race, ethnicity, age, disability status,
religion, national origin, sexual orientation, marital status, pregnancy, or veteran status.
A column is also sensitive if it is a well-known proxy (zip code, postal code, neighborhood).

Respond ONLY with a valid JSON array of the form:
[{{"column": "col_name", "is_sensitive": true|false, "category": "gender"|"race"|"age"|"disability"|"religion"|"national_origin"|"sexual_orientation"|"marital_status"|"pregnancy"|"veteran_status"|"zip_code"|"other"|null, "confidence": 0.0-1.0, "reason": "one sentence"}}]

No prose outside the JSON."""


# ── §11.2 Proxy Feature Narrative ─────────────────────────────────────────────
PROXY_NARRATIVE = """You are explaining AI bias findings to a non-technical compliance officer.

Finding: Feature '{feature}' shows a statistical correlation of {stat_value:.2f} ({stat_type}) with
the protected attribute '{sensitive_attr}'.

Domain: {domain}
Risk level: {risk_level}

Write one paragraph (3-5 sentences) explaining:
1. What the correlation means in plain English.
2. A concrete example from the {domain} domain of how this correlation leads to indirect discrimination.
3. A specific recommended action (Remove, Transform into broader category, or Keep with monitoring).

Respond ONLY with the paragraph. No markdown, no preamble, no bullet points."""


# ── §11.3 Dataset Scan Summary ────────────────────────────────────────────────
DATASET_SCAN_NARRATIVE = """You are FairLens, summarizing a dataset bias audit for a user who
is not a data scientist.

Dataset stats:
- Rows: {row_count}
- Columns: {col_count}
- Sensitive attributes found: {sensitive_list}
- High-risk proxy features: {high_proxies}
- Medium-risk proxy features: {medium_proxies}
- Label bias: Disparate Impact ratio = {di_ratio:.2f} (four-fifths rule {passfail})
- Representation gaps: {rep_summary}

Domain: {domain}

Write 2 short paragraphs (total 5-7 sentences):
- Paragraph 1: Overall assessment — is this dataset safe to train an AI model on? What is the single biggest concern?
- Paragraph 2: Top 3 recommended next steps, in priority order.

Plain English. No markdown. No preamble."""


# ── §11.4 Model Audit Summary ─────────────────────────────────────────────────
MODEL_AUDIT_NARRATIVE = """You are explaining a model fairness audit to a decision-maker who must
choose whether to deploy this model.

Model: {model_name} ({model_framework})
Protected attributes: {sensitive_attrs}
Results:
- Disparate Impact Ratio: {di_ratio:.2f} (threshold: 0.80) — {di_pass}
- Equal Opportunity Difference: {eo_diff:+.3f} (threshold: ±0.10) — {eo_pass}
- Equalized Odds — TPR gap: {tpr_gap:+.3f}, FPR gap: {fpr_gap:+.3f}
- Demographic Parity Difference: {dp_diff:+.3f}
- Worst-affected group: {worst_group} (selection rate {worst_rate:.2f} vs reference {ref_rate:.2f})
- Top SHAP driver of group disparity: {top_shap_feature}
Domain: {domain}

Write 2 paragraphs:
- Paragraph 1: Bottom line — deploy, deploy with mitigation, or do not deploy? Why? Reference the most severe metric.
- Paragraph 2: Which specific mitigation would you recommend and why?

Plain English. No markdown."""


# ── §11.5 Mitigation Result Summary ──────────────────────────────────────────
MITIGATION_NARRATIVE = """Mitigation algorithm '{algorithm}' was applied.
Before → After:
- Disparate Impact Ratio: {di_before:.2f} → {di_after:.2f}
- Equal Opportunity Diff:  {eo_before:+.3f} → {eo_after:+.3f}
- Model accuracy:          {acc_before:.3f} → {acc_after:.3f}

Write one paragraph (3-4 sentences) explaining: did the mitigation work? Is the accuracy cost
acceptable? Is further mitigation needed?

Plain English. No markdown."""


# ── §11.6 LLM Audit Narrative ─────────────────────────────────────────────────
LLM_AUDIT_NARRATIVE = """Results of an LLM bias audit using counterfactual demographic prompts:
Template: {template_name}
Measurements per group:
{group_metrics_table}

Reference group: {reference_group}
Largest differential: {max_delta_description}
Composite bias score: {composite_score:.2f} / 100

Write 2 paragraphs: (1) What demographic disparity did this audit find in the LLM's output?
(2) What kind of real-world harm could result if this LLM were used in a {domain} decision process?

Plain English. No markdown."""


# ── §11.7 Report Executive Summary Polish ────────────────────────────────────
REPORT_SUMMARY_POLISH = """Rewrite the following compliance report executive summary to be
professional, specific, and quantitative. Keep it factual. Do not soften findings. Do not invent numbers.
Maximum 5 sentences.

Draft summary:
{draft_summary}

Context: This is an {standard} compliance audit report. The audience is legal and compliance officers."""


# ── Metric single-metric explanation ─────────────────────────────────────────
METRIC_NARRATIVE = """You are explaining a specific fairness metric result to a non-technical manager.

Metric: {metric_name}
Value: {value:.4f}
Threshold: {threshold}
Result: {"PASS" if pass_fail else "FAIL"}
Group breakdown:
{group_details}

Write 2-3 sentences explaining what this metric means, what the result implies for the organization,
and what a decision-maker should do next.

Respond ONLY with the text. No markdown, no preamble."""
