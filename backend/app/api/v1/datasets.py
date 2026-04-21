"""
Datasets API — /api/v1/datasets
Handles file upload (multipart) and triggers async scan.
"""
import tempfile
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile

from app.config import settings
from app.core.storage import upload_file
from app.dependencies import get_current_user
from app.schemas.dataset import DatasetOut, DatasetScanRequest
from app.services import firestore_repo as repo
from app.services.dataset_scanner import scan_dataset

router = APIRouter(prefix="/datasets", tags=["datasets"])

MAX_BYTES = settings.MAX_UPLOAD_MB * 1024 * 1024


@router.post("/upload", status_code=201)
async def upload_dataset(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    projectId: str = Form(...),
    labelCol: str = Form(None),
    favorableLabel: str = Form(None),
    user=Depends(get_current_user),
):
    # Validate extension
    allowed = {".csv", ".tsv", ".json"}
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in allowed:
        raise HTTPException(status_code=422, detail=f"File type '{suffix}' not supported. Use CSV/TSV/JSON.")

    # Stream to temp file, check size
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        total = 0
        while chunk := await file.read(65_536):
            total += len(chunk)
            if total > MAX_BYTES:
                raise HTTPException(status_code=413, detail=f"File exceeds {settings.MAX_UPLOAD_MB}MB limit")
            tmp.write(chunk)
        tmp_path = tmp.name

    # Create Firestore doc first to get ID
    dataset = repo.create_dataset(
        project_id=projectId,
        user_id=user["uid"],
        filename=file.filename or "dataset.csv",
        gcs_path="",  # will be updated below
        size_bytes=total,
        label_col=labelCol,
        favorable_label=favorableLabel,
    )
    dataset_id = dataset["id"]

    # Upload to GCS
    gcs_path = f"datasets/{user['uid']}/{dataset_id}{suffix}"
    upload_file(tmp_path, gcs_path, file.content_type or "text/csv")
    Path(tmp_path).unlink(missing_ok=True)

    # Update GCS path
    repo.update_dataset_status(dataset_id, "uploaded", 0.0, extra={"gcsPath": gcs_path})

    return {"id": dataset_id, "status": "uploaded", "filename": file.filename, "sizeBytes": total}


@router.post("/{dataset_id}/scan", status_code=202)
def scan_dataset_endpoint(
    dataset_id: str,
    body: DatasetScanRequest,
    background_tasks: BackgroundTasks,
    user=Depends(get_current_user),
):
    dataset = repo.get_dataset(dataset_id, user["uid"])
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    if dataset.get("status") == "scanning":
        raise HTTPException(status_code=409, detail="Scan already in progress")

    if body.declaredSensitiveCols:
        repo.update_dataset_status(dataset_id, "uploaded", 0.0, extra={"declaredSensitiveCols": body.declaredSensitiveCols})

    background_tasks.add_task(
        scan_dataset,
        dataset_id=dataset_id,
        gcs_path=dataset["gcsPath"],
        user_id=user["uid"],
    )

    return {"datasetId": dataset_id, "status": "scanning"}


@router.get("/{dataset_id}")
def get_dataset(dataset_id: str, user=Depends(get_current_user)):
    dataset = repo.get_dataset(dataset_id, user["uid"])
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return dataset


@router.delete("/{dataset_id}", status_code=204)
def delete_dataset(dataset_id: str, user=Depends(get_current_user)):
    deleted = repo.delete_dataset(dataset_id, user["uid"])
    if not deleted:
        raise HTTPException(status_code=404, detail="Dataset not found")
