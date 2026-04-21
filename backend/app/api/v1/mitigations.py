"""
Mitigations API — /api/v1/audits/{id}/mitigate and /api/v1/mitigations
"""
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from fastapi.responses import RedirectResponse

from app.dependencies import get_current_user
from app.schemas.mitigation import MitigateRequest
from app.services import firestore_repo as repo
from app.services.mitigator import run_mitigation
from app.core.storage import signed_url

router = APIRouter(tags=["mitigations"])


@router.post("/audits/{audit_id}/mitigate", status_code=202)
def mitigate(
    audit_id: str,
    body: MitigateRequest,
    background_tasks: BackgroundTasks,
    user=Depends(get_current_user),
):
    audit = repo.get_audit(audit_id, user["uid"])
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    if audit.get("status") != "completed":
        raise HTTPException(status_code=409, detail="Audit must be completed before mitigation")

    mitigation = repo.create_mitigation(audit_id, user["uid"], body.algorithm)
    mitigation_id = mitigation["id"]

    background_tasks.add_task(
        run_mitigation,
        mitigation_id=mitigation_id,
        audit_id=audit_id,
        algorithm=body.algorithm,
        user_id=user["uid"],
    )

    return {"mitigationId": mitigation_id, "status": "running"}


@router.get("/mitigations/{mitigation_id}")
def get_mitigation(mitigation_id: str, user=Depends(get_current_user)):
    mitigation = repo.get_mitigation(mitigation_id, user["uid"])
    if not mitigation:
        raise HTTPException(status_code=404, detail="Mitigation not found")
    return mitigation


@router.get("/mitigations/{mitigation_id}/remediated-model")
def download_remediated_model(mitigation_id: str, user=Depends(get_current_user)):
    mitigation = repo.get_mitigation(mitigation_id, user["uid"])
    if not mitigation:
        raise HTTPException(status_code=404, detail="Mitigation not found")

    gcs_path = mitigation.get("remediatedModelGcsPath")
    if not gcs_path:
        raise HTTPException(status_code=404, detail="No remediated model available for this mitigation")

    url = signed_url(gcs_path, expires_in_minutes=15)
    return RedirectResponse(url=url, status_code=302)
