"""
Common enums, ID types, and error shapes shared across schemas.
"""
from enum import Enum
from typing import Any

from pydantic import BaseModel


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class AuditStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class DatasetStatus(str, Enum):
    UPLOADED = "uploaded"
    SCANNING = "scanning"
    SCANNED = "scanned"
    FAILED = "failed"


class Domain(str, Enum):
    HIRING = "hiring"
    HEALTHCARE = "healthcare"
    FINANCE = "finance"
    EDUCATION = "education"
    OTHER = "other"


class ComplianceStandard(str, Enum):
    EU_AI_ACT = "eu_ai_act"
    NYC_LL144 = "nyc_ll144"
    EEOC = "eeoc"
    MODEL_CARD = "model_card"


class MitigationAlgorithm(str, Enum):
    REWEIGHING = "reweighing"
    EQUALIZED_ODDS_PP = "equalized_odds_pp"


class LLMTemplate(str, Enum):
    HIRING = "hiring"
    HEALTHCARE = "healthcare"
    LENDING = "lending"


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: Any | None = None
    requestId: str | None = None
