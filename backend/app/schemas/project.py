"""
Project Pydantic schemas — Create, Update, Out.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.common import Domain


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    domain: Domain


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=120)
    domain: Optional[Domain] = None


class ProjectOut(BaseModel):
    id: str
    ownerId: str
    name: str
    domain: Domain
    createdAt: datetime
    updatedAt: datetime
