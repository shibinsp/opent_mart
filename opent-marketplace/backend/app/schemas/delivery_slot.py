"""
Delivery slot schemas for Opent hyperlocal marketplace.
"""
from datetime import date, datetime, time
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class DeliverySlotBase(BaseModel):
    """Base schema for delivery slot."""
    slot_date: date
    start_time: time
    end_time: time
    max_orders: int = Field(..., ge=1, le=1000)

    @field_validator("end_time")
    @classmethod
    def validate_end_time(cls, v: time, info) -> time:
        """Ensure end_time is after start_time."""
        start_time = info.data.get("start_time")
        if start_time and v <= start_time:
            raise ValueError("end_time must be after start_time")
        return v


class DeliverySlotCreate(DeliverySlotBase):
    """Schema for creating a delivery slot."""
    vendor_id: UUID


class DeliverySlotUpdate(BaseModel):
    """Schema for updating a delivery slot."""
    max_orders: Optional[int] = Field(None, ge=1, le=1000)
    is_available: Optional[bool] = None


class DeliverySlotBulkCreate(BaseModel):
    """Schema for bulk creating delivery slots."""
    vendor_id: UUID
    slots: List[DeliverySlotBase] = Field(..., min_length=1, max_length=100)


class DeliverySlotInDB(DeliverySlotBase):
    """Schema for delivery slot as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    vendor_id: UUID
    current_orders: int = 0
    is_available: bool = True
    created_at: datetime
    updated_at: datetime


class DeliverySlotResponse(DeliverySlotInDB):
    """Schema for delivery slot API response."""
    is_full: bool = False
    remaining_capacity: int = 0


class DeliverySlotListResponse(BaseModel):
    """Schema for list of delivery slots response."""
    model_config = ConfigDict(from_attributes=True)

    items: List[DeliverySlotResponse]
    total: int


class DeliverySlotFilterParams(BaseModel):
    """Schema for delivery slot filter parameters."""
    vendor_id: UUID
    from_date: date
    to_date: date
    only_available: bool = False

    @field_validator("to_date")
    @classmethod
    def validate_date_range(cls, v: date, info) -> date:
        """Ensure to_date is not before from_date."""
        from_date = info.data.get("from_date")
        if from_date and v < from_date:
            raise ValueError("to_date must be on or after from_date")
        return v


class DeliverySlotAvailabilityRequest(BaseModel):
    """Schema for checking slot availability."""
    vendor_id: UUID
    slot_date: date
    start_time: time
    end_time: time


class DeliverySlotAvailabilityResponse(BaseModel):
    """Schema for slot availability response."""
    is_available: bool
    available_capacity: int
    max_orders: int
    current_orders: int
    alternative_slots: List[DeliverySlotResponse] = []


class DeliverySlotSelection(BaseModel):
    """Schema for selecting a delivery slot."""
    slot_id: UUID


class DeliverySlotGroupByDate(BaseModel):
    """Schema for delivery slots grouped by date."""
    date: date
    slots: List[DeliverySlotResponse]
    is_today: bool = False
    is_tomorrow: bool = False
