"""Database engine and session management.

This module creates the SQLAlchemy engine and provides a dependency
function to yield database sessions to API routes.
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

# Create the SQLAlchemy engine.
# pool_pre_ping=True helps recover from dropped connections.
engine = create_engine(
    str(settings.DATABASE_URL),
    pool_pre_ping=True,
    echo=settings.DEBUG,  # Logs SQL in development
)

# SessionLocal is a factory for creating new Session objects.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that provides a database session.

    Yields a session and guarantees it is closed after the request
    completes, even if an exception is raised.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
