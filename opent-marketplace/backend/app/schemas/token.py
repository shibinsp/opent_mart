"""
Token schemas for Opent hyperlocal marketplace.

Schemas for JWT access and refresh tokens used in authentication endpoints.
"""
from typing import Optional

from pydantic import BaseModel, Field


class Token(BaseModel):
    """Schema for token response (login/refresh)."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = Field(..., description="Access token expiry in seconds")


class RefreshToken(BaseModel):
    """Schema for refresh token request."""
    refresh_token: str = Field(..., description="Valid refresh token")
