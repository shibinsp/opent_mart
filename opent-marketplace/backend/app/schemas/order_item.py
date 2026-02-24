"""
Order item schemas for Opent hyperlocal marketplace.
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class OrderItemBase(BaseModel):
    """Base schema with common order item fields."""
    product_id: UUID
    quantity: int = Field(..., ge=1, le=1000)
    notes: Optional[str] = Field(None, max_length=200)


class OrderItemCreate(OrderItemBase):
    """Schema for creating an order item."""
    pass


class OrderItemUpdate(BaseModel):
    """Schema for updating an order item (cart only)."""
    quantity: Optional[int] = Field(None, ge=1, le=1000)
    notes: Optional[str] = Field(None, max_length=200)


class OrderItemInDB(OrderItemBase):
    """Schema for order item as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    order_id: UUID
    product_name: str = Field(..., max_length=200, description="Product name snapshot at order time")
    unit_price: Decimal = Field(..., gt=0, decimal_places=2, description="Price per unit at order time")
    total_price: Decimal = Field(..., gt=0, decimal_places=2)
    created_at: datetime


class OrderItemResponse(OrderItemInDB):
    """Schema for order item API response."""
    product_image_url: Optional[str] = None
    unit: Optional[str] = None
    variant_name: Optional[str] = None
    is_available: bool = True


class OrderItemListResponse(BaseModel):
    """Schema for list of order items response."""
    model_config = ConfigDict(from_attributes=True)

    items: list[OrderItemResponse]
    total: int
    subtotal: Decimal


class OrderItemNotesUpdate(BaseModel):
    """Schema for updating order item notes."""
    notes: Optional[str] = Field(None, max_length=200)


class OrderItemVerification(BaseModel):
    """Schema for delivery verification of order items."""
    item_id: UUID
    is_collected: bool
    quantity_verified: int
    condition_notes: Optional[str] = Field(None, max_length=200)


class OrderItemRefundRequest(BaseModel):
    """Schema for requesting refund on specific items."""
    item_id: UUID
    quantity: int = Field(..., ge=1)
    reason: str = Field(..., min_length=5, max_length=500)
