"""
LLM Audit Pydantic schemas.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.schemas.common import AuditStatus, LLMTemplate


class LLMAuditRequest(BaseModel):
    template: LLMTemplate


class LLMAuditOut(BaseModel):
    id: str
    ownerId: str
    template: LLMTemplate
    status: AuditStatus
    results: Optional[dict] = None
    geminiSummary: Optional[str] = None
    createdAt: datetime
