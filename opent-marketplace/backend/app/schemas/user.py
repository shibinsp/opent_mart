"""
User schemas for Opent hyperlocal marketplace.
"""
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserRole:
    """User role constants."""
    CUSTOMER = "customer"
    VENDOR = "vendor"
    DELIVERY = "delivery"
    ADMIN = "admin"


class UserBase(BaseModel):
    """Base schema with common user fields."""
    phone: str = Field(..., min_length=10, max_length=15, pattern=r"^\+?[0-9]{10,15}$")
    email: Optional[EmailStr] = None
    full_name: str = Field(..., min_length=2, max_length=100)
    role: str = Field(default="customer", pattern=r"^(customer|vendor|delivery|admin)$")


class UserCreate(UserBase):
    """Schema for user registration."""
    password: Optional[str] = Field(None, min_length=8, max_length=100)


class UserRegister(UserBase):
    """Schema for user self-registration."""
    password: Optional[str] = Field(None, min_length=8, max_length=100)


class UserUpdate(BaseModel):
    """Schema for updating user profile (admin)."""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    avatar_url: Optional[str] = Field(None, max_length=500)
    is_active: Optional[bool] = None


class UserUpdateMe(BaseModel):
    """Schema for user self-updating their own profile."""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    avatar_url: Optional[str] = Field(None, max_length=500)


class PasswordChange(BaseModel):
    """Schema for changing password (current user)."""
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=100)


class UserInDB(UserBase):
    """Schema for user as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    password_hash: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: bool = True
    is_verified: bool = False
    last_login_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class UserResponse(UserBase):
    """Schema for user API response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    avatar_url: Optional[str] = None
    is_active: bool
    is_verified: bool
    created_at: datetime


class UserProfileResponse(UserResponse):
    """Schema for detailed user profile response."""
    address_count: int = 0
    order_count: int = 0
    vendor_id: Optional[UUID] = None


class UserLocationUpdate(BaseModel):
    """Schema for updating user location."""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    accuracy: Optional[float] = Field(None, ge=0)


class UserPasswordChange(BaseModel):
    """Schema for changing password."""
    current_password: str = Field(..., min_length=1)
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


class UserPhoneUpdate(BaseModel):
    """Schema for updating phone number (requires OTP verification)."""
    new_phone: str = Field(..., min_length=10, max_length=15, pattern=r"^\+?[0-9]{10,15}$")
    otp: str = Field(..., min_length=6, max_length=6, pattern=r"^\d{6}$")


class UserListResponse(BaseModel):
    """Schema for paginated user list response."""
    model_config = ConfigDict(from_attributes=True)

    items: list[UserResponse]
    total: int
    page: int
    page_size: int
    pages: int


class UserFilterParams(BaseModel):
    """Schema for user filter parameters (admin)."""
    role: Optional[str] = Field(None, pattern=r"^(customer|vendor|delivery|admin)$")
    is_active: Optional[bool] = None
    is_verified: Optional[bool] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    search: Optional[str] = Field(None, min_length=2, max_length=100)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
