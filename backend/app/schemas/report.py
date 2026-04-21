"""
Report Pydantic schemas.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.schemas.common import ComplianceStandard


class ReportCreate(BaseModel):
    auditId: str
    standard: ComplianceStandard


class ReportOut(BaseModel):
    id: str
    ownerId: str
    auditId: str
    standard: ComplianceStandard
    pdfGcsPath: Optional[str] = None
    signedUrl: Optional[str] = None
    signedUrlExpiresAt: Optional[datetime] = None
    createdAt: datetime
