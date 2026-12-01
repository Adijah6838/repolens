"""RepoLens FastAPI application entrypoint."""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.api.v1.auth import router as auth_router
from app.api.v1.repositories import router as repos_router
from app.api.v1.jobs import router as jobs_router
from app.api.v1.findings import router as findings_router

APP_NAME = "RepoLens"
APP_VERSION = "0.1.0"

# Initialize rate limiter (limits based on IP address)
limiter = Limiter(key_func=get_remote_address)


def create_app() -> FastAPI:
    application = FastAPI(
        title=APP_NAME,
        version=APP_VERSION,
        description="AI-Powered Code Review and Repository Intelligence Engine.",
    )

    # Attach rate limiter state and error handler
    application.state.limiter = limiter
    application.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    # CORS Middleware
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Security Headers Middleware
    @application.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response

    @application.get("/health", tags=["system"])
    async def health_check() -> dict[str, str]:
        return {"status": "ok", "service": APP_NAME, "version": APP_VERSION}

    # Feature routers
    application.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])
    application.include_router(repos_router, prefix="/api/v1/repositories", tags=["repositories"])
    application.include_router(jobs_router, prefix="/api/v1/jobs", tags=["jobs"])
    application.include_router(findings_router, prefix="/api/v1/findings", tags=["findings"])

    return application


app = create_app()
