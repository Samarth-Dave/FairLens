"""
Model Audit API — /api/v1/audits
"""
import tempfile
from pathlib import Path
from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile

from app.core.storage import upload_file
from app.dependencies import get_current_user
from app.services import firestore_repo as repo
from app.services.model_auditor import audit_model

router = APIRouter(prefix="/audits", tags=["audits"])

MAX_MODEL_BYTES = 20 * 1024 * 1024  # 20 MB


@router.post("", status_code=202)
async def create_audit(
    background_tasks: BackgroundTasks,
    projectId: str = Form(...),
    datasetId: str = Form(...),
    labelCol: str = Form(...),
    favorableLabel: str = Form("1"),
    sensitiveCols: List[str] = Form(...),
    modelFile: UploadFile = File(...),
    user=Depends(get_current_user),
):
    # Validate pkl
    suffix = Path(modelFile.filename or "").suffix.lower()
    if suffix not in {".pkl", ".pickle"}:
        raise HTTPException(status_code=422, detail="Only .pkl / .pickle model files accepted")

    # Stream model to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pkl") as tmp:
        total = 0
        while chunk := await modelFile.read(65_536):
            total += len(chunk)
            if total > MAX_MODEL_BYTES:
                raise HTTPException(status_code=413, detail="Model file exceeds 20MB limit")
            tmp.write(chunk)
        tmp_path = tmp.name

    # Create audit doc
    dataset = repo.get_dataset(datasetId, user["uid"])
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    audit = repo.create_audit(
        project_id=projectId,
        dataset_id=datasetId,
        user_id=user["uid"],
        model_gcs_path="",
        sensitive_cols=sensitiveCols,
        label_col=labelCol,
        favorable_label=int(favorableLabel),
    )
    audit_id = audit["id"]

    # Upload model
    gcs_path = f"models/{user['uid']}/{audit_id}.pkl"
    upload_file(tmp_path, gcs_path, "application/octet-stream")
    Path(tmp_path).unlink(missing_ok=True)

    # Update model path
    from app.core.firebase import db
    db().collection("audits").document(audit_id).update({"modelGcsPath": gcs_path})

    background_tasks.add_task(
        audit_model,
        audit_id=audit_id,
        model_gcs_path=gcs_path,
        dataset_gcs_path=dataset["gcsPath"],
        sensitive_cols=sensitiveCols,
        label_col=labelCol,
        favorable_label=int(favorableLabel),
        user_id=user["uid"],
    )

    return {"auditId": audit_id, "status": "running"}


@router.get("/{audit_id}")
def get_audit(audit_id: str, user=Depends(get_current_user)):
    audit = repo.get_audit(audit_id, user["uid"])
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    return audit
