"""Pydantic schemas for user-related endpoints."""

from pydantic import BaseModel


class UserResponse(BaseModel):
    name: str
    role: str | None
