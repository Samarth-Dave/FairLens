"""
Firestore repository — all Firestore reads/writes go through here.
No other service / route file imports firebase_admin.firestore directly.

All methods enforce ownerId ownership.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from google.cloud.firestore_v1.base_query import FieldFilter

from app.core.firebase import db

logger = logging.getLogger(__name__)

_SENTINEL = object()


def _now() -> datetime:
    return datetime.now(tz=timezone.utc)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _col(name: str):
    return db().collection(name)


def _doc_to_dict(doc) -> dict | None:
    if not doc.exists:
        return None
    data = doc.to_dict()
    data["id"] = doc.id
    # Convert Firestore Timestamps to datetime
    for k, v in data.items():
        if hasattr(v, "to_datetime"):
            data[k] = v.to_datetime()
    return data


# ── Users ─────────────────────────────────────────────────────────────────────

def upsert_user(uid: str, email: str, display_name: str) -> dict:
    ref = _col("users").document(uid)
    data = {"email": email, "displayName": display_name, "plan": "free"}
    ref.set(data, merge=True)
    return {"id": uid, **data}


# ── Projects ──────────────────────────────────────────────────────────────────

def create_project(user_id: str, name: str, domain: str) -> dict:
    now = _now()
    data = {
        "ownerId": user_id,
        "name": name,
        "domain": domain,
        "createdAt": now,
        "updatedAt": now,
    }
    ref = _col("projects").add(data)[1]
    return {"id": ref.id, **data}


def list_projects(user_id: str) -> list[dict]:
    docs = (
        _col("projects")
        .where(filter=FieldFilter("ownerId", "==", user_id))
        .order_by("createdAt", direction="DESCENDING")
        .stream()
    )
    return [_doc_to_dict(d) for d in docs if _doc_to_dict(d)]


def get_project(project_id: str, user_id: str) -> dict | None:
    doc = _col("projects").document(project_id).get()
    data = _doc_to_dict(doc)
    if data and data.get("ownerId") != user_id:
        return None
    return data


def delete_project(project_id: str, user_id: str) -> bool:
    doc = get_project(project_id, user_id)
    if not doc:
        return False
    _col("projects").document(project_id).delete()
    return True


# ── Datasets ──────────────────────────────────────────────────────────────────

def create_dataset(
    project_id: str,
    user_id: str,
    filename: str,
    gcs_path: str,
    size_bytes: int,
    label_col: str | None = None,
    favorable_label: Any = None,
) -> dict:
    now = _now()
    data = {
        "projectId": project_id,
        "ownerId": user_id,
        "filename": filename,
        "gcsPath": gcs_path,
        "sizeBytes": size_bytes,
        "labelCol": label_col,
        "favorableLabel": favorable_label,
        "declaredSensitiveCols": [],
        "status": "uploaded",
        "progress": 0.0,
        "results": None,
        "error": None,
        "createdAt": now,
    }
    ref = _col("datasets").add(data)[1]
    return {"id": ref.id, **data}


def get_dataset(dataset_id: str, user_id: str) -> dict | None:
    doc = _col("datasets").document(dataset_id).get()
    data = _doc_to_dict(doc)
    if data and data.get("ownerId") != user_id:
        return None
    return data


def update_dataset_status(
    dataset_id: str,
    status: str,
    progress: float,
    results: dict | None = None,
    error: str | None = None,
    extra: dict | None = None,
) -> None:
    updates: dict = {"status": status, "progress": progress}
    if results is not None:
        updates["results"] = results
    if error is not None:
        updates["error"] = error
    if extra:
        updates.update(extra)
    _col("datasets").document(dataset_id).update(updates)


def list_datasets(project_id: str, user_id: str) -> list[dict]:
    docs = (
        _col("datasets")
        .where(filter=FieldFilter("projectId", "==", project_id))
        .where(filter=FieldFilter("ownerId", "==", user_id))
        .stream()
    )
    return [_doc_to_dict(d) for d in docs if _doc_to_dict(d)]


def delete_dataset(dataset_id: str, user_id: str) -> bool:
    doc = get_dataset(dataset_id, user_id)
    if not doc:
        return False
    _col("datasets").document(dataset_id).delete()
    return True


# ── Audits ────────────────────────────────────────────────────────────────────

def create_audit(
    project_id: str,
    dataset_id: str,
    user_id: str,
    model_gcs_path: str,
    sensitive_cols: list[str],
    label_col: str,
    favorable_label: Any,
) -> dict:
    now = _now()
    data = {
        "projectId": project_id,
        "datasetId": dataset_id,
        "ownerId": user_id,
        "modelGcsPath": model_gcs_path,
        "modelFramework": "sklearn",
        "sensitiveCols": sensitive_cols,
        "labelCol": label_col,
        "favorableLabel": favorable_label,
        "status": "pending",
        "progress": 0.0,
        "results": None,
        "error": None,
        "createdAt": now,
    }
    ref = _col("audits").add(data)[1]
    return {"id": ref.id, **data}


def get_audit(audit_id: str, user_id: str) -> dict | None:
    doc = _col("audits").document(audit_id).get()
    data = _doc_to_dict(doc)
    if data and data.get("ownerId") != user_id:
        return None
    return data


def update_audit_status(
    audit_id: str,
    status: str,
    progress: float,
    results: dict | None = None,
    error: str | None = None,
) -> None:
    updates: dict = {"status": status, "progress": progress}
    if results is not None:
        updates["results"] = results
    if error is not None:
        updates["error"] = error
    _col("audits").document(audit_id).update(updates)


# ── Mitigations ───────────────────────────────────────────────────────────────

def create_mitigation(audit_id: str, user_id: str, algorithm: str) -> dict:
    now = _now()
    data = {
        "auditId": audit_id,
        "ownerId": user_id,
        "algorithm": algorithm,
        "status": "pending",
        "beforeMetrics": None,
        "afterMetrics": None,
        "accuracyDelta": None,
        "remediatedModelGcsPath": None,
        "geminiSummary": None,
        "createdAt": now,
    }
    ref = _col("mitigations").add(data)[1]
    return {"id": ref.id, **data}


def get_mitigation(mitigation_id: str, user_id: str) -> dict | None:
    doc = _col("mitigations").document(mitigation_id).get()
    data = _doc_to_dict(doc)
    if data and data.get("ownerId") != user_id:
        return None
    return data


def update_mitigation(mitigation_id: str, updates: dict) -> None:
    _col("mitigations").document(mitigation_id).update(updates)


# ── LLM Audits ────────────────────────────────────────────────────────────────

def create_llm_audit(user_id: str, template: str) -> dict:
    now = _now()
    data = {
        "ownerId": user_id,
        "template": template,
        "status": "pending",
        "results": None,
        "geminiSummary": None,
        "createdAt": now,
    }
    ref = _col("llm_audits").add(data)[1]
    return {"id": ref.id, **data}


def get_llm_audit(llm_audit_id: str, user_id: str) -> dict | None:
    doc = _col("llm_audits").document(llm_audit_id).get()
    data = _doc_to_dict(doc)
    if data and data.get("ownerId") != user_id:
        return None
    return data


def update_llm_audit(llm_audit_id: str, updates: dict) -> None:
    _col("llm_audits").document(llm_audit_id).update(updates)


# ── Reports ───────────────────────────────────────────────────────────────────

def create_report(
    audit_id: str,
    user_id: str,
    standard: str,
    pdf_gcs_path: str,
    signed_url: str,
    signed_url_expires_at: datetime,
) -> dict:
    now = _now()
    data = {
        "ownerId": user_id,
        "auditId": audit_id,
        "standard": standard,
        "pdfGcsPath": pdf_gcs_path,
        "signedUrl": signed_url,
        "signedUrlExpiresAt": signed_url_expires_at,
        "createdAt": now,
    }
    ref = _col("reports").add(data)[1]
    return {"id": ref.id, **data}


def get_report(report_id: str, user_id: str) -> dict | None:
    doc = _col("reports").document(report_id).get()
    data = _doc_to_dict(doc)
    if data and data.get("ownerId") != user_id:
        return None
    return data


def list_reports(user_id: str) -> list[dict]:
    docs = (
        _col("reports")
        .where(filter=FieldFilter("ownerId", "==", user_id))
        .order_by("createdAt", direction="DESCENDING")
        .stream()
    )
    return [_doc_to_dict(d) for d in docs if _doc_to_dict(d)]
