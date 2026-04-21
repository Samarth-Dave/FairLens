"""
Projects CRUD API — /api/v1/projects
"""
from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_current_user
from app.schemas.project import ProjectCreate, ProjectOut
from app.services import firestore_repo as repo

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", status_code=201, response_model=ProjectOut)
def create_project(body: ProjectCreate, user=Depends(get_current_user)):
    project = repo.create_project(user["uid"], body.name, body.domain)
    return _to_out(project)


@router.get("", response_model=list[ProjectOut])
def list_projects(user=Depends(get_current_user)):
    return [_to_out(p) for p in repo.list_projects(user["uid"])]


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: str, user=Depends(get_current_user)):
    project = repo.get_project(project_id, user["uid"])
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return _to_out(project)


@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: str, user=Depends(get_current_user)):
    deleted = repo.delete_project(project_id, user["uid"])
    if not deleted:
        raise HTTPException(status_code=404, detail="Project not found")


def _to_out(p: dict) -> dict:
    return {
        "id": p["id"],
        "ownerId": p["ownerId"],
        "name": p["name"],
        "domain": p["domain"],
        "createdAt": p.get("createdAt"),
        "updatedAt": p.get("updatedAt") or p.get("createdAt"),
    }
