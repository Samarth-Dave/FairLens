"""
Dataset Pydantic schemas.
"""
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel

from app.schemas.common import DatasetStatus


class ColumnInfo(BaseModel):
    name: str
    dtype: str


class SensitivityMapEntry(BaseModel):
    column: str
    isSensitive: bool
    category: Optional[str] = None
    confidence: float
    source: str  # "lexicon" | "value_pattern" | "gemini"


class ProxyFinding(BaseModel):
    feature: str
    sensitiveAttribute: str
    statistic: float
    statisticType: str  # "cramers_v" | "eta_squared" | "mutual_info"
    riskLevel: str      # "HIGH" | "MEDIUM" | "LOW"
    explanation: str


class DatasetScanResult(BaseModel):
    sensitivityMap: list[SensitivityMapEntry]
    representation: dict[str, list[dict]]
    labelBias: Optional[dict] = None
    proxies: list[ProxyFinding]
    geminiSummary: str


class DatasetOut(BaseModel):
    id: str
    projectId: str
    ownerId: str
    filename: str
    gcsPath: str
    sizeBytes: int
    rowCount: Optional[int] = None
    columns: Optional[list[ColumnInfo]] = None
    declaredSensitiveCols: list[str] = []
    labelCol: Optional[str] = None
    favorableLabel: Optional[Any] = None
    status: DatasetStatus
    progress: float = 0.0
    results: Optional[DatasetScanResult] = None
    error: Optional[str] = None
    createdAt: datetime


class DatasetScanRequest(BaseModel):
    declaredSensitiveCols: list[str] = []
