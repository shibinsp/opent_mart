"""
Delivery schemas for Opent hyperlocal marketplace.

Schemas for delivery staff management, delivery tracking, and performance metrics.
"""
from datetime import datetime, date
from decimal import Decimal
from typing import List, Optional, Dict, Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class DeliveryStaffBase(BaseModel):
    """Base schema for delivery staff."""
    phone: str = Field(..., min_length=10, max_length=15, pattern=r"^\+?[0-9]{10,15}$")
    full_name: str = Field(..., min_length=2, max_length=100)
    email: Optional[str] = Field(None, max_length=255)


class DeliveryStaffCreate(DeliveryStaffBase):
    """Schema for creating delivery staff."""
    password: Optional[str] = Field(None, min_length=8, max_length=100)
    vendor_id: UUID


class DeliveryStaffUpdate(BaseModel):
    """Schema for updating delivery staff."""
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[str] = Field(None, max_length=255)
    avatar_url: Optional[str] = Field(None, max_length=500)
    password: Optional[str] = Field(None, min_length=8, max_length=100)


class DeliveryStaffInDB(DeliveryStaffBase):
    """Schema for delivery staff as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    role: str = "delivery"
    avatar_url: Optional[str] = None
    is_active: bool = True
    is_verified: bool = False
    last_login_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class DeliveryStaffResponse(DeliveryStaffInDB):
    """Schema for delivery staff API response."""
    pass


class DeliveryStaffListResponse(BaseModel):
    """Schema for list of delivery staff."""
    model_config = ConfigDict(from_attributes=True)

    items: List[DeliveryStaffResponse]
    total: int


class DeliveryStaffAvailabilityUpdate(BaseModel):
    """Schema for updating delivery staff availability."""
    is_available: bool


class DeliveryStaffLocationUpdate(BaseModel):
    """Schema for updating delivery staff location."""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    accuracy: Optional[float] = Field(None, ge=0)


class DeliveryStaffLocation(BaseModel):
    """Schema for delivery staff location."""
    staff_id: UUID
    latitude: float
    longitude: float
    accuracy: Optional[float] = None
    updated_at: datetime


class DeliveryStatusUpdate(BaseModel):
    """Schema for updating delivery status."""
    status: str = Field(..., pattern=r"^(ready|out_for_delivery|delivered|cancelled)$")
    reason: Optional[str] = Field(None, max_length=500)


class DeliveryRouteWaypoint(BaseModel):
    """Schema for delivery route waypoint."""
    type: str = Field(..., pattern=r"^(pickup|dropoff|waypoint)$")
    name: str
    address: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    phone: Optional[str] = None
    instructions: Optional[str] = None


class DeliveryRouteResponse(BaseModel):
    """Schema for delivery route response."""
    order_id: UUID
    waypoints: List[DeliveryRouteWaypoint]
    estimated_distance_km: Optional[float] = None
    estimated_duration_min: Optional[int] = None
    polyline: Optional[str] = None  # Encoded polyline for map rendering


class DeliveryHistoryFilter(BaseModel):
    """Schema for delivery history filter."""
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    limit: int = Field(default=50, ge=1, le=100)


class DeliveryHistoryItem(BaseModel):
    """Schema for delivery history item."""
    order_id: UUID
    order_number: str
    status: str
    total: Decimal
    delivered_at: Optional[datetime] = None
    customer_name: Optional[str] = None
    delivery_address: Optional[Dict[str, Any]] = None
    rating: Optional[int] = None


class DeliveryHistoryResponse(BaseModel):
    """Schema for delivery history response."""
    items: List[DeliveryHistoryItem]
    total: int


class DeliveryStats(BaseModel):
    """Schema for delivery performance statistics."""
    model_config = ConfigDict(from_attributes=True)

    staff_id: UUID
    total_deliveries: int = 0
    today_deliveries: int = 0
    week_deliveries: int = 0
    month_deliveries: int = 0
    active_orders: int = 0
    average_delivery_time_min: Optional[float] = None
    average_rating: float = Field(default=0.0, ge=0, le=5)
    completion_rate: float = Field(default=100.0, ge=0, le=100)
    earnings_today: Decimal = Decimal("0.00")
    earnings_week: Decimal = Decimal("0.00")
    earnings_month: Decimal = Decimal("0.00")


class DeliveryAssignmentResponse(BaseModel):
    """Schema for delivery assignment response."""
    order_id: UUID
    order_number: str
    status: str
    delivery_person_id: Optional[UUID] = None
    assigned_at: Optional[datetime] = None
    message: str


class DeliveryCompletionRequest(BaseModel):
    """Schema for delivery completion request."""
    otp: str = Field(..., min_length=4, max_length=4, pattern=r"^\d{4}$")
    photo_proof_url: Optional[str] = Field(None, max_length=500)
    notes: Optional[str] = Field(None, max_length=500)
    customer_signature_url: Optional[str] = Field(None, max_length=500)


class DeliveryCompletionResponse(BaseModel):
    """Schema for delivery completion response."""
    order_id: UUID
    order_number: str
    status: str
    delivered_at: datetime
    delivery_time_minutes: Optional[int] = None
    message: str


class DeliveryTrackingUpdate(BaseModel):
    """Schema for real-time delivery tracking update."""
    order_id: UUID
    status: str
    location: Optional[Dict[str, float]] = None  # lat, lng
    estimated_arrival: Optional[datetime] = None
    message: Optional[str] = None


class DeliveryBulkSlotCreate(BaseModel):
    """Schema for bulk creating delivery slots."""
    start_date: date
    end_date: date
    days_of_week: List[int] = Field(default=[0, 1, 2, 3, 4, 5, 6], description="0=Monday, 6=Sunday")
    start_time: str = Field(..., pattern=r"^([01]?[0-9]|2[0-3]):[0-5][0-9]$")
    end_time: str = Field(..., pattern=r"^([01]?[0-9]|2[0-3]):[0-5][0-9]$")
    max_orders: int = Field(default=10, ge=1, le=100)
    slot_duration_minutes: int = Field(default=60, ge=30, le=240)
