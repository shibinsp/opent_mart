"""
Authentication schemas for Opent hyperlocal marketplace.
"""
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class OTPRequest(BaseModel):
    """Schema for requesting OTP."""
    phone: Optional[str] = Field(None, min_length=10, max_length=15, pattern=r"^\+?[0-9]{10,15}$")
    email: Optional[EmailStr] = None

    @field_validator("phone")
    @classmethod
    def validate_phone_or_email(cls, v: Optional[str], info) -> Optional[str]:
        """Ensure either phone or email is provided."""
        email = info.data.get("email")
        if not v and not email:
            raise ValueError("either phone or email must be provided")
        return v


class OTPVerify(BaseModel):
    """Schema for verifying OTP."""
    phone: Optional[str] = Field(None, min_length=10, max_length=15, pattern=r"^\+?[0-9]{10,15}$")
    email: Optional[EmailStr] = None
    otp: str = Field(..., min_length=6, max_length=6, pattern=r"^\d{6}$")

    @field_validator("phone")
    @classmethod
    def validate_phone_or_email(cls, v: Optional[str], info) -> Optional[str]:
        """Ensure either phone or email is provided."""
        email = info.data.get("email")
        if not v and not email:
            raise ValueError("either phone or email must be provided")
        return v


class TokenResponse(BaseModel):
    """Schema for token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = Field(..., description="Access token expiry in seconds")
    refresh_expires_in: int = Field(..., description="Refresh token expiry in seconds")


class TokenRefresh(BaseModel):
    """Schema for refreshing access token."""
    refresh_token: str


class TokenPayload(BaseModel):
    """Schema for JWT token payload."""
    sub: UUID  # User ID
    exp: datetime
    iat: datetime
    type: str = Field(..., pattern=r"^(access|refresh)$")
    role: str
    jti: Optional[str] = None  # JWT ID for token blacklisting


class LoginRequest(BaseModel):
    """Schema for login with password."""
    phone: Optional[str] = Field(None, min_length=10, max_length=15, pattern=r"^\+?[0-9]{10,15}$")
    email: Optional[EmailStr] = None
    password: str = Field(..., min_length=1)

    @field_validator("phone")
    @classmethod
    def validate_phone_or_email(cls, v: Optional[str], info) -> Optional[str]:
        """Ensure either phone or email is provided."""
        email = info.data.get("email")
        if not v and not email:
            raise ValueError("either phone or email must be provided")
        return v


class PasswordResetRequest(BaseModel):
    """Schema for requesting password reset."""
    phone: Optional[str] = Field(None, min_length=10, max_length=15, pattern=r"^\+?[0-9]{10,15}$")
    email: Optional[EmailStr] = None

    @field_validator("phone")
    @classmethod
    def validate_phone_or_email(cls, v: Optional[str], info) -> Optional[str]:
        """Ensure either phone or email is provided."""
        email = info.data.get("email")
        if not v and not email:
            raise ValueError("either phone or email must be provided")
        return v


class PasswordResetConfirm(BaseModel):
    """Schema for confirming password reset."""
    token: str
    new_password: str = Field(..., min_length=8, max_length=100)
    confirm_password: str = Field(..., min_length=8, max_length=100)

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v: str, info) -> str:
        """Ensure new_password and confirm_password match."""
        new_password = info.data.get("new_password")
        if new_password and v != new_password:
            raise ValueError("passwords do not match")
        return v


class DeliveryStaffInvite(BaseModel):
    """Schema for inviting delivery staff."""
    phone: str = Field(..., min_length=10, max_length=15, pattern=r"^\+?[0-9]{10,15}$")
    name: str = Field(..., min_length=2, max_length=100)
    vehicle_type: Optional[str] = Field(None, max_length=50)


class DeliveryStaffLogin(BaseModel):
    """Schema for delivery staff login."""
    phone: str = Field(..., min_length=10, max_length=15, pattern=r"^\+?[0-9]{10,15}$")
    invite_code: str = Field(..., min_length=6, max_length=20)
    new_password: Optional[str] = Field(None, min_length=8, max_length=100)


class AuthResponse(BaseModel):
    """Schema for authentication response with user data."""
    user: "UserResponse"
    tokens: TokenResponse
    is_new_user: bool = False


# Forward reference resolution
from .user import UserResponse
AuthResponse.model_rebuild()
