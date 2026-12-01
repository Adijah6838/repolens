"""Repository endpoints."""

from fastapi import APIRouter, Depends, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Annotated

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.repository import Repository
from app.models.analysis_job import AnalysisJob, JobStatus
from app.models.finding import Finding
from app.schemas.repository import RepositoryCreate, RepositoryResponse
from app.services.git_service import clone_or_pull_repository
from app.analysis.orchestrator import analyze_repository_directory
from app.db.session import SessionLocal

router = APIRouter()


def run_analysis_task(job_id: int, repo_url: str, repo_name: str, repo_id: int):
    """Background task to clone the repo, analyze it, and save findings."""
    db = SessionLocal()
    try:
        job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
        if not job:
            return

        job.status = JobStatus.RUNNING
        db.commit()

        local_path = clone_or_pull_repository(repo_url, repo_name)

        findings_count = 0
        for finding_data in analyze_repository_directory(local_path):
            # Ensure metrics is purely JSON-serializable (no bytes, no nodes)
            metrics = finding_data.get("metrics")
            if metrics:
                metrics = {k: str(v) for k, v in metrics.items()}

            finding = Finding(
                repository_id=repo_id,
                rule=finding_data["rule"],
                severity=finding_data["severity"],
                file_path=finding_data["file_path"],
                line_number=finding_data["line_number"],
                message=finding_data["message"],
                metrics=metrics
            )
            db.add(finding)
            findings_count += 1
            
            if findings_count % 100 == 0:
                db.commit()

        db.commit()
        job.status = JobStatus.COMPLETED
        db.commit()

    except Exception as e:
        if job:
            job.status = JobStatus.FAILED
            job.error_message = str(e)[:1000]
            db.commit()
    finally:
        db.close()


@router.post("/", response_model=RepositoryResponse, status_code=status.HTTP_201_CREATED)
def create_repository(
    repo_in: RepositoryCreate,
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    new_repo = Repository(
        name=repo_in.name,
        url=repo_in.url,
        default_branch=repo_in.default_branch,
        owner_id=current_user.id,
    )
    db.add(new_repo)
    db.commit()
    db.refresh(new_repo)

    job = AnalysisJob(repository_id=new_repo.id)
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(
        run_analysis_task, job.id, new_repo.url, new_repo.name, new_repo.id
    )
    return new_repo


@router.get("/", response_model=list[RepositoryResponse])
def list_repositories(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    return db.query(Repository).filter(Repository.owner_id == current_user.id).all()
