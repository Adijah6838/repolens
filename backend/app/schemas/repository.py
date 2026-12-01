"""Pydantic schemas for Repository data."""

from datetime import datetime
from pydantic import BaseModel, HttpUrl, Field


class RepositoryCreate(BaseModel):
    """Schema for registering a new repository."""
    name: str = Field(min_length=1, max_length=255)
    url: str = Field(description="Git repository URL (HTTPS or SSH)")
    default_branch: str = "main"


class RepositoryResponse(BaseModel):
    """Schema for returning repository details."""
    id: int
    name: str
    url: str
    default_branch: str
    owner_id: int
    created_at: datetime

    model_config = {"from_attributes": True}
