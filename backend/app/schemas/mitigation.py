"""
Mitigation Pydantic schemas.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.schemas.common import AuditStatus, MitigationAlgorithm


class MitigateRequest(BaseModel):
    algorithm: MitigationAlgorithm


class MitigationResult(BaseModel):
    beforeMetrics: dict
    afterMetrics: dict
    accuracyDelta: float
    remediatedModelGcsPath: Optional[str] = None
    geminiSummary: Optional[str] = None


class MitigationOut(BaseModel):
    id: str
    auditId: str
    ownerId: str
    algorithm: MitigationAlgorithm
    status: AuditStatus
    beforeMetrics: Optional[dict] = None
    afterMetrics: Optional[dict] = None
    accuracyDelta: Optional[float] = None
    remediatedModelGcsPath: Optional[str] = None
    geminiSummary: Optional[str] = None
    createdAt: datetime
