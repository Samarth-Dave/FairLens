"""
Reports API — /api/v1/reports
"""
from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_current_user
from app.schemas.report import ReportCreate
from app.services import firestore_repo as repo
from app.services.report_generator import generate_report
from app.core.storage import signed_url

router = APIRouter(prefix="/reports", tags=["reports"])


@router.post("", status_code=201)
def create_report(body: ReportCreate, user=Depends(get_current_user)):
    audit = repo.get_audit(body.auditId, user["uid"])
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    if audit.get("status") != "completed":
        raise HTTPException(status_code=409, detail="Audit must be completed before generating a report")

    # Create placeholder doc
    expires_at = datetime.now(tz=timezone.utc) + timedelta(minutes=60)
    report = repo.create_report(
        audit_id=body.auditId,
        user_id=user["uid"],
        standard=body.standard,
        pdf_gcs_path="",
        signed_url="",
        signed_url_expires_at=expires_at,
    )
    report_id = report["id"]

    try:
        url = generate_report(report_id, body.auditId, body.standard, user["uid"])
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {exc}")

    gcs_path = f"reports/{user['uid']}/{report_id}.pdf"
    # Update doc
    from app.core.firebase import db
    db().collection("reports").document(report_id).update({
        "pdfGcsPath": gcs_path,
        "signedUrl": url,
        "signedUrlExpiresAt": expires_at,
    })

    return {"id": report_id, "signedUrl": url, "standard": body.standard, "auditId": body.auditId}


@router.get("/{report_id}")
def get_report(report_id: str, user=Depends(get_current_user)):
    report = repo.get_report(report_id, user["uid"])
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    # Refresh signed URL if expired
    expires_at = report.get("signedUrlExpiresAt")
    if expires_at and isinstance(expires_at, datetime):
        if expires_at < datetime.now(tz=timezone.utc):
            gcs_path = report.get("pdfGcsPath", "")
            if gcs_path:
                new_url = signed_url(gcs_path, expires_in_minutes=60)
                new_expires = datetime.now(tz=timezone.utc) + timedelta(minutes=60)
                from app.core.firebase import db
                db().collection("reports").document(report_id).update({
                    "signedUrl": new_url,
                    "signedUrlExpiresAt": new_expires,
                })
                report["signedUrl"] = new_url

    return report
