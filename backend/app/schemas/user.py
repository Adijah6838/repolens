"""Pydantic schemas for User data validation."""

from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """Schema for incoming user registration requests."""
    email: EmailStr
    password: str = Field(min_length=8, description="Password must be at least 8 characters")


class UserLogin(BaseModel):
    """Schema for incoming login requests."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Schema for returning user data (never includes the password)."""
    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
