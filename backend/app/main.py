"""RepoLens FastAPI application entrypoint."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.auth import router as auth_router
from app.api.v1.repositories import router as repos_router
from app.api.v1.jobs import router as jobs_router
from app.api.v1.findings import router as findings_router

APP_NAME = "RepoLens"
APP_VERSION = "0.1.0"


def create_app() -> FastAPI:
    application = FastAPI(
        title=APP_NAME,
        version=APP_VERSION,
        description=(
            "AI-Powered Code Review and Repository Intelligence Engine. "
            "Ingests Git repositories, analyzes source code and produces "
            "reproducible quality reports."
        ),
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.get("/health", tags=["system"])
    async def health_check() -> dict[str, str]:
        return {"status": "ok", "service": APP_NAME, "version": APP_VERSION}

    application.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])
    application.include_router(repos_router, prefix="/api/v1/repositories", tags=["repositories"])
    application.include_router(jobs_router, prefix="/api/v1/jobs", tags=["jobs"])
    application.include_router(findings_router, prefix="/api/v1/findings", tags=["findings"])

    return application


app = create_app()
