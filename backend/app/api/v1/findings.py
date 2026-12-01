"""Findings endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Annotated
from pydantic import BaseModel
from datetime import datetime

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.repository import Repository
from app.models.finding import Finding

router = APIRouter()


class FindingResponse(BaseModel):
    id: int
    repository_id: int
    rule: str
    severity: str
    file_path: str
    line_number: int
    message: str
    metrics: dict | None
    created_at: datetime

    model_config = {"from_attributes": True}


@router.get("/repository/{repo_id}", response_model=list[FindingResponse])
def get_findings(
    repo_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    repo = db.query(Repository).filter(
        Repository.id == repo_id, 
        Repository.owner_id == current_user.id
    ).first()
    
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found or not owned by user")

    findings = db.query(Finding).filter(Finding.repository_id == repo_id).all()
    return findings
