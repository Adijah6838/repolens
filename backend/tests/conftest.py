"""Shared pytest fixtures and test database setup."""

import pytest
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Import the FastAPI instance explicitly with an alias
from app.main import app as fastapi_app
from app.db.base import Base
from app.db.session import get_db
import app.models

SQLALCHEMY_DATABASE_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    fastapi_app.dependency_overrides[get_db] = override_get_db
    with TestClient(fastapi_app) as c:
        yield c
    fastapi_app.dependency_overrides.clear()


@pytest.fixture
def temp_python_file(tmp_path: Path):
    def _create_file(code: str) -> Path:
        file_path = tmp_path / "test_sample.py"
        file_path.write_text(code)
        return file_path
    return _create_file


@pytest.fixture
def temp_js_file(tmp_path: Path):
    def _create_file(code: str) -> Path:
        file_path = tmp_path / "test_sample.js"
        file_path.write_text(code)
        return file_path
    return _create_file
