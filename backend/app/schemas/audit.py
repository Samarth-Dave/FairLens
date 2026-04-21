"""
Audit (model audit) Pydantic schemas.
"""
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel

from app.schemas.common import AuditStatus


class FairnessMetric(BaseModel):
    name: str
    difference: Optional[float] = None
    ratio: Optional[float] = None
    byGroup: dict[str, float]
    threshold: float
    passed: bool
    explanation: str


class ModelAuditResult(BaseModel):
    overallRiskScore: int  # 0-100
    metrics: dict[str, FairnessMetric]
    intersectional: dict[str, dict[str, dict]]
    shapSummary: list[dict]
    geminiSummary: str


class AuditOut(BaseModel):
    id: str
    projectId: str
    datasetId: str
    ownerId: str
    modelGcsPath: str
    modelFramework: str
    sensitiveCols: list[str]
    labelCol: str
    favorableLabel: Any
    status: AuditStatus
    progress: float = 0.0
    results: Optional[ModelAuditResult] = None
    error: Optional[str] = None
    createdAt: datetime
