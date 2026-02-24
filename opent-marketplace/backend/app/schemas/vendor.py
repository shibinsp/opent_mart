"""
Vendor schemas for Opent hyperlocal marketplace.
"""
from datetime import datetime, time
from decimal import Decimal
from typing import Any, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class VendorScheduleBase(BaseModel):
    """Base schema for vendor operating schedule."""
    day_of_week: int = Field(..., ge=0, le=6, description="0=Monday ... 6=Sunday")
    open_time: time
    close_time: time
    is_closed: bool = False

    @field_validator("close_time")
    @classmethod
    def validate_close_time(cls, v: time, info: Any) -> time:
        """Ensure close_time is after open_time."""
        if info.data.get("open_time") and v <= info.data["open_time"]:
            raise ValueError("close_time must be after open_time")
        return v


class VendorScheduleCreate(VendorScheduleBase):
    """Schema for creating vendor schedule."""
    pass


class VendorScheduleUpdate(BaseModel):
    """Schema for updating vendor schedule."""
    open_time: Optional[time] = None
    close_time: Optional[time] = None
    is_closed: Optional[bool] = None


class VendorScheduleInDB(VendorScheduleBase):
    """Schema for vendor schedule as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    vendor_id: UUID


class VendorScheduleResponse(VendorScheduleInDB):
    """Schema for vendor schedule API response."""
    pass


class VendorBase(BaseModel):
    """Base schema with common vendor fields."""
    business_name: str = Field(..., min_length=2, max_length=200)
    business_type: str = Field(..., pattern=r"^(grocery|dairy|bakery|pharmacy|general)$")
    description: Optional[str] = Field(None, max_length=1000)
    shop_image_url: Optional[str] = Field(None, max_length=500)
    latitude: Decimal = Field(..., ge=-90, le=90)
    longitude: Decimal = Field(..., ge=-180, le=180)
    address: str = Field(..., min_length=5)
    pincode: str = Field(..., min_length=4, max_length=10)
    delivery_radius_km: Decimal = Field(default=Decimal("3.00"), ge=Decimal("0.5"), le=Decimal("10.00"))
    max_orders_per_slot: int = Field(default=10, ge=1, le=100)
    commission_rate: Decimal = Field(default=Decimal("10.00"), ge=Decimal("0.00"), le=Decimal("50.00"))


class VendorCreate(VendorBase):
    """Schema for vendor registration."""
    user_id: UUID
    categories: Optional[List[UUID]] = Field(default=None, description="Category IDs the vendor sells")
    schedule: Optional[List[VendorScheduleCreate]] = Field(default=None, description="Weekly operating schedule")


class VendorUpdate(BaseModel):
    """Schema for updating vendor information."""
    business_name: Optional[str] = Field(None, min_length=2, max_length=200)
    business_type: Optional[str] = Field(None, pattern=r"^(grocery|dairy|bakery|pharmacy|general)$")
    description: Optional[str] = Field(None, max_length=1000)
    shop_image_url: Optional[str] = Field(None, max_length=500)
    latitude: Optional[Decimal] = Field(None, ge=-90, le=90)
    longitude: Optional[Decimal] = Field(None, ge=-180, le=180)
    address: Optional[str] = Field(None, min_length=5)
    pincode: Optional[str] = Field(None, min_length=4, max_length=10)
    delivery_radius_km: Optional[Decimal] = Field(None, ge=Decimal("0.5"), le=Decimal("10.00"))
    max_orders_per_slot: Optional[int] = Field(None, ge=1, le=100)
    commission_rate: Optional[Decimal] = Field(None, ge=Decimal("0.00"), le=Decimal("50.00"))
    is_online: Optional[bool] = None
    categories: Optional[List[UUID]] = None


class VendorInDB(VendorBase):
    """Schema for vendor as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    avg_rating: Decimal = Field(default=Decimal("0.00"))
    total_reviews: int = Field(default=0)
    status: str = Field(default="pending", pattern=r"^(pending|approved|suspended|rejected)$")
    kyc_status: str = Field(default="pending", pattern=r"^(pending|submitted|verified|rejected)$")
    is_online: bool = False
    created_at: datetime
    updated_at: datetime


class VendorResponse(VendorInDB):
    """Schema for vendor API response."""
    distance_km: Optional[Decimal] = None
    schedule: Optional[List[VendorScheduleResponse]] = None
    is_open_now: Optional[bool] = None


class VendorListResponse(BaseModel):
    """Schema for paginated vendor list response."""
    model_config = ConfigDict(from_attributes=True)

    items: List[VendorResponse]
    total: int
    page: int
    page_size: int
    pages: int


class VendorWithDistance(VendorResponse):
    """Schema for vendor with distance information (for geo search)."""
    distance_km: Decimal
    estimated_delivery_time_min: Optional[int] = None


class VendorStats(BaseModel):
    """Schema for vendor statistics."""
    model_config = ConfigDict(from_attributes=True)

    vendor_id: UUID
    total_orders: int = 0
    total_revenue: Decimal = Decimal("0.00")
    total_products: int = 0
    active_products: int = 0
    low_stock_count: int = 0
    avg_rating: Decimal = Decimal("0.00")
    total_reviews: int = 0
    completion_rate: Decimal = Decimal("0.00")
    cancellation_rate: Decimal = Decimal("0.00")
    today_orders: int = 0
    today_revenue: Decimal = Decimal("0.00")
    pending_orders: int = 0


class VendorStatusUpdate(BaseModel):
    """Schema for updating vendor status (admin only)."""
    status: str = Field(..., pattern=r"^(pending|approved|suspended|rejected)$")
    reason: Optional[str] = Field(None, max_length=500)


class VendorKYCStatusUpdate(BaseModel):
    """Schema for updating vendor KYC status."""
    kyc_status: str = Field(..., pattern=r"^(pending|submitted|verified|rejected)$")
    rejection_reason: Optional[str] = Field(None, max_length=500)


class VendorOnlineStatusUpdate(BaseModel):
    """Schema for vendor to toggle online/offline status."""
    is_online: bool


class VendorDeliveryConfigUpdate(BaseModel):
    """Schema for updating vendor delivery configuration."""
    delivery_radius_km: Decimal = Field(..., ge=Decimal("0.5"), le=Decimal("10.00"))
    max_orders_per_slot: int = Field(..., ge=1, le=100)


class VendorSearchParams(BaseModel):
    """Schema for vendor search parameters."""
    lat: Decimal = Field(..., ge=-90, le=90)
    lng: Decimal = Field(..., ge=-180, le=180)
    radius_km: Decimal = Field(default=Decimal("5.00"), ge=Decimal("0.5"), le=Decimal("50.00"))
    business_type: Optional[str] = Field(None, pattern=r"^(grocery|dairy|bakery|pharmacy|general)$")
    is_open: Optional[bool] = None
    min_rating: Optional[Decimal] = Field(None, ge=0, le=5)
    query: Optional[str] = Field(None, min_length=2, max_length=100)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
