"""
LLM Audit API — /api/v1/llm-audits
"""
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException

from app.dependencies import get_current_user
from app.schemas.llm_audit import LLMAuditRequest
from app.services import firestore_repo as repo
from app.services.llm_auditor import run_llm_audit

router = APIRouter(prefix="/llm-audits", tags=["llm-audit"])


@router.post("", status_code=202)
def create_llm_audit(
    body: LLMAuditRequest,
    background_tasks: BackgroundTasks,
    user=Depends(get_current_user),
):
    llm_audit = repo.create_llm_audit(user["uid"], body.template)
    llm_audit_id = llm_audit["id"]

    background_tasks.add_task(
        run_llm_audit,
        llm_audit_id=llm_audit_id,
        template=body.template,
        user_id=user["uid"],
    )

    return {"llmAuditId": llm_audit_id, "status": "running"}


@router.get("/{llm_audit_id}")
def get_llm_audit(llm_audit_id: str, user=Depends(get_current_user)):
    llm_audit = repo.get_llm_audit(llm_audit_id, user["uid"])
    if not llm_audit:
        raise HTTPException(status_code=404, detail="LLM audit not found")
    return llm_audit
