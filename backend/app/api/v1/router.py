"""
API v1 router — combines all resource routers.
"""
from fastapi import APIRouter

from app.api.v1 import health, projects, datasets, audits, mitigations, llm_audit, reports

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(projects.router)
api_router.include_router(datasets.router)
api_router.include_router(audits.router)
api_router.include_router(mitigations.router)
api_router.include_router(llm_audit.router)
api_router.include_router(reports.router)
