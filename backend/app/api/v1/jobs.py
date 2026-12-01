"""Background Job endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Annotated

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.analysis_job import AnalysisJob
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()


class JobResponse(BaseModel):
    id: int
    repository_id: int
    status: str
    error_message: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


@router.get("/{job_id}", response_model=JobResponse)
def get_job_status(
    job_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """Check the status of a background analysis job."""
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
