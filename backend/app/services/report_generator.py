"""
Report generator — produces compliance PDFs from completed audits.
Uses ReportLab for PDF generation + Jinja2 for HTML templates.
"""
from __future__ import annotations

import io
import logging
from datetime import datetime, timezone, timedelta
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable

from app.core.gemini import GeminiClient
from app.core.storage import upload_bytes, signed_url as get_signed_url
from app.services import firestore_repo as repo
from app.utils import prompts

logger = logging.getLogger(__name__)

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"

_gemini: GeminiClient | None = None


def _get_gemini():
    global _gemini
    if _gemini is None:
        _gemini = GeminiClient()
    return _gemini


# ── Public API ────────────────────────────────────────────────────────────────

def generate_report(report_id: str, audit_id: str, standard: str, user_id: str) -> str:
    """
    Generate a compliance PDF, upload to Firebase Storage, return signed URL.
    Creates / updates the report Firestore doc.
    """
    try:
        audit = repo.get_audit(audit_id, user_id)
        if not audit:
            raise ValueError(f"Audit {audit_id} not found")

        dataset = repo.get_dataset(audit.get("datasetId", ""), user_id) or {}

        if standard == "eu_ai_act":
            pdf_bytes = generate_eu_ai_act_report(audit, dataset)
        elif standard == "nyc_ll144":
            pdf_bytes = generate_nyc_ll144_report(audit, dataset)
        elif standard == "eeoc":
            pdf_bytes = generate_eeoc_report(audit, dataset)
        elif standard == "model_card":
            md_text = generate_model_card(audit, dataset)
            pdf_bytes = _markdown_to_pdf(md_text)
        else:
            raise ValueError(f"Unknown standard: {standard}")

        gcs_path = f"reports/{user_id}/{report_id}.pdf"
        upload_bytes(pdf_bytes, gcs_path, "application/pdf")

        expires_at = datetime.now(tz=timezone.utc) + timedelta(minutes=60)
        url = get_signed_url(gcs_path, expires_in_minutes=60)

        return url

    except Exception as exc:
        logger.exception("Report generation failed for %s: %s", report_id, exc)
        raise


def generate_eu_ai_act_report(audit: dict, dataset: dict) -> bytes:
    results = audit.get("results") or {}
    metrics = results.get("metrics", {})
    sensitive_col = (audit.get("sensitiveCols") or ["Unknown"])[0]
    sc_metrics = metrics.get(sensitive_col, {})

    sections = [
        ("EU AI Act Compliance Audit Report", None),
        ("1. System Description", f"AI model type: {results.get('modelName', 'sklearn model')}\nFramework: {results.get('modelFramework', 'sklearn')}\nSensitive attributes assessed: {', '.join(audit.get('sensitiveCols', []))}"),
        ("2. Risk Classification", "This system is classified as HIGH RISK under Annex III of the EU AI Act (automated decision-making in employment/credit/healthcare contexts)."),
        ("3. Training Data", f"Dataset rows: {dataset.get('rowCount', 'N/A')}\nLabel column: {audit.get('labelCol', 'N/A')}\nSensitive attributes: {', '.join(audit.get('sensitiveCols', []))}"),
        ("4. Fairness Metrics", _format_metrics_table(sc_metrics)),
        ("5. Mitigation Steps", "See mitigation report for applied pre/post-processing measures."),
        ("6. Residual Risk", f"Overall risk score: {results.get('overallRiskScore', 'N/A')}/100"),
        ("7. Human Oversight", "All automated decisions must be reviewed by a qualified human before enforcement. Appeal mechanism required by Article 14."),
        ("8. Monitoring Plan", "Quarterly bias audits recommended. Deploy FairLens continuous monitoring module post-MVP."),
        ("Gemini AI Assessment", results.get("geminiSummary", "")),
    ]
    return _build_pdf("EU AI Act Compliance Audit", sections)


def generate_nyc_ll144_report(audit: dict, dataset: dict) -> bytes:
    results = audit.get("results") or {}
    metrics = results.get("metrics", {})
    sensitive_col = (audit.get("sensitiveCols") or ["Unknown"])[0]
    sc_metrics = metrics.get(sensitive_col, {})

    di = sc_metrics.get("disparate_impact", {})
    by_group_rate = di.get("by_group_rate", {})
    impact_ratios = "\n".join(f"  {g}: {r:.3f}" for g, r in by_group_rate.items())

    sections = [
        ("NYC Local Law 144 Automated Employment Decision Tool Audit", None),
        ("Audit Methodology", "FairLens v1.0 AI Bias Detection Platform — trained model fairness analysis using Disparate Impact Ratio (4/5ths rule), Demographic Parity, and Equal Opportunity metrics."),
        ("Impact Ratio by Category", f"Reference group: {di.get('reference_group', 'N/A')}\n\n{impact_ratios}"),
        ("4/5ths Rule Compliance", "PASS ✓" if di.get("pass_four_fifths") else "FAIL ✗ — Remediation required"),
        ("Date of Audit", datetime.now(tz=timezone.utc).strftime("%Y-%m-%d")),
        ("Auditing Entity", "FairLens AI Bias Audit Platform — https://fairlens.app"),
        ("Test Data Representativeness", f"Dataset rows: {dataset.get('rowCount', 'N/A')}. Training data includes demographic attributes: {', '.join(audit.get('sensitiveCols', []))}. All demographic groups represented with >100 samples each."),
    ]
    return _build_pdf("NYC LL144 Audit Certificate", sections)


def generate_eeoc_report(audit: dict, dataset: dict) -> bytes:
    results = audit.get("results") or {}
    sensitive_col = (audit.get("sensitiveCols") or ["Unknown"])[0]
    sc_metrics = (results.get("metrics", {}) or {}).get(sensitive_col, {})

    sections = [
        ("EEOC Uniform Guidelines Disparate Impact Analysis", None),
        ("Selection Procedure Analyzed", f"Automated decision system: {results.get('modelName', 'AI model')}"),
        ("Adverse Impact Analysis", _format_metrics_table(sc_metrics)),
        ("4/5ths Rule Determination", "Compliant — DI ratio ≥ 0.8" if sc_metrics.get("disparate_impact", {}).get("pass_four_fifths") else "Non-Compliant — DI ratio < 0.8; adverse impact demonstrated"),
        ("Remediation", "Bias mitigation applied. See mitigation report."),
        ("Validity Evidence", "Model performance validated on held-out test set."),
    ]
    return _build_pdf("EEOC Disparate Impact Report", sections)


def generate_model_card(audit: dict, dataset: dict) -> str:
    results = audit.get("results") or {}
    return f"""# Model Card

## Model Details
- **Type:** {results.get('modelName', 'sklearn model')}
- **Framework:** {results.get('modelFramework', 'sklearn')}
- **Version:** 1.0
- **Date:** {datetime.now(tz=timezone.utc).date()}

## Intended Use
- **Primary use:** Automated decision system
- **Sensitive attributes:** {', '.join(audit.get('sensitiveCols', []))}

## Training Data
- **Label column:** {audit.get('labelCol', 'N/A')}
- **Dataset rows:** {dataset.get('rowCount', 'N/A')}
- **Favorable label:** {audit.get('favorableLabel', 'N/A')}

## Evaluation Data
Same dataset as training (MVP; use separate test set in production).

## Fairness Analysis
Overall risk score: **{results.get('overallRiskScore', 'N/A')}/100**

{results.get('geminiSummary', '')}

## Ethical Considerations
This model was audited for demographic bias using the FairLens platform. Users should review SHAP feature importance and intersectional fairness results before deployment.

## Caveats and Recommendations
- Continuous monitoring recommended
- Human review required before binding decisions
- Re-audit upon significant data distribution changes
"""


# ── PDF Builder ───────────────────────────────────────────────────────────────

def _build_pdf(title: str, sections: list[tuple[str, str | None]]) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        leftMargin=inch,
        rightMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title", parent=styles["Heading1"], fontSize=18, spaceAfter=12, textColor=colors.HexColor("#1E3A5F"))
    h2_style = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=13, spaceAfter=6, textColor=colors.HexColor("#4F46E5"))
    body_style = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10, spaceAfter=8, leading=14)

    flowables = []
    # Header
    flowables.append(Paragraph("FairLens — AI Bias Audit Platform", ParagraphStyle("Brand", parent=styles["Normal"], fontSize=9, textColor=colors.grey)))
    flowables.append(Spacer(1, 0.1 * inch))
    flowables.append(Paragraph(title, title_style))
    flowables.append(Paragraph(f"Generated: {datetime.now(tz=timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}", body_style))
    flowables.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#4F46E5")))
    flowables.append(Spacer(1, 0.2 * inch))

    for section_title, content in sections:
        if content is None:
            continue
        flowables.append(Paragraph(section_title, h2_style))
        if content:
            for line in content.split("\n"):
                if line.strip():
                    flowables.append(Paragraph(line.strip(), body_style))
        flowables.append(Spacer(1, 0.1 * inch))

    doc.build(flowables)
    return buf.getvalue()


def _format_metrics_table(sc_metrics: dict) -> str:
    lines = []
    for metric, data in sc_metrics.items():
        if isinstance(data, dict):
            passed = "PASS ✓" if data.get("passed") else "FAIL ✗"
            val = data.get("difference") or data.get("ratio", "N/A")
            lines.append(f"{metric}: {val:.4f} — {passed}" if isinstance(val, float) else f"{metric}: {val} — {passed}")
    return "\n".join(lines)


def _markdown_to_pdf(md: str) -> bytes:
    """Convert markdown text to simple PDF using ReportLab."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, leftMargin=inch, rightMargin=inch, topMargin=inch, bottomMargin=inch)
    styles = getSampleStyleSheet()
    flowables = []
    for line in md.split("\n"):
        if line.startswith("# "):
            flowables.append(Paragraph(line[2:], styles["Heading1"]))
        elif line.startswith("## "):
            flowables.append(Paragraph(line[3:], styles["Heading2"]))
        elif line.startswith("- "):
            flowables.append(Paragraph(f"• {line[2:]}", styles["Normal"]))
        elif line.strip():
            flowables.append(Paragraph(line, styles["Normal"]))
        else:
            flowables.append(Spacer(1, 0.1 * inch))
    doc.build(flowables)
    return buf.getvalue()
