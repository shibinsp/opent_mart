"""
Cart schemas for Opent hyperlocal marketplace.
"""
from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CartItemBase(BaseModel):
    """Base schema for cart item."""
    product_id: UUID
    quantity: int = Field(..., ge=1, le=1000)
    variant_id: Optional[UUID] = None
    notes: Optional[str] = Field(None, max_length=200)


class CartItemCreate(CartItemBase):
    """Schema for adding item to cart."""
    pass


class CartItemUpdate(BaseModel):
    """Schema for updating cart item."""
    quantity: int = Field(..., ge=1, le=1000)


class CartItemNotesUpdate(BaseModel):
    """Schema for updating cart item notes."""
    notes: Optional[str] = Field(None, max_length=200)


class CartItemInDB(CartItemBase):
    """Schema for cart item as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    cart_id: UUID
    added_at: datetime
    updated_at: datetime


class CartItemResponse(CartItemInDB):
    """Schema for cart item API response."""
    product_name: Optional[str] = None
    product_image_url: Optional[str] = None
    vendor_id: Optional[UUID] = None
    vendor_name: Optional[str] = None
    unit_price: Optional[Decimal] = None
    total_price: Optional[Decimal] = None
    mrp: Optional[Decimal] = None
    unit: Optional[str] = None
    stock_available: Optional[int] = None
    is_available: bool = True
    max_quantity: Optional[int] = None
    discount_percent: Optional[Decimal] = None


class CartVendorGroup(BaseModel):
    """Schema for cart items grouped by vendor."""
    vendor_id: UUID
    vendor_name: str
    vendor_rating: Optional[Decimal] = None
    min_order_amount: Optional[Decimal] = None
    delivery_fee: Decimal = Decimal("0.00")
    free_delivery_above: Optional[Decimal] = None
    items: List[CartItemResponse]
    subtotal: Decimal
    is_all_available: bool = True


class CartBase(BaseModel):
    """Base schema for cart."""
    user_id: UUID


class CartCreate(CartBase):
    """Schema for creating a cart."""
    pass


class CartInDB(CartBase):
    """Schema for cart as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    session_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class CartResponse(CartInDB):
    """Schema for cart API response."""
    items: List[CartItemResponse] = []
    vendor_groups: List[CartVendorGroup] = []
    total_items: int = 0
    total_quantity: int = 0
    subtotal: Decimal = Decimal("0.00")
    delivery_fee: Decimal = Decimal("0.00")
    discount: Decimal = Decimal("0.00")
    tax: Decimal = Decimal("0.00")
    total: Decimal = Decimal("0.00")
    savings: Decimal = Decimal("0.00")
    is_empty: bool = True
    has_unavailable_items: bool = False


class CartSummary(BaseModel):
    """Schema for cart summary."""
    model_config = ConfigDict(from_attributes=True)

    total_items: int
    total_quantity: int
    subtotal: Decimal
    delivery_fee: Decimal
    discount: Decimal
    tax: Decimal
    total: Decimal
    savings: Decimal


class CartClearRequest(BaseModel):
    """Schema for clearing cart."""
    vendor_id: Optional[UUID] = None  # Clear only items from specific vendor if provided


class CartMergeRequest(BaseModel):
    """Schema for merging guest cart with user cart."""
    guest_session_id: str


class CartApplyCouponRequest(BaseModel):
    """Schema for applying coupon to cart."""
    coupon_code: str = Field(..., min_length=1, max_length=50)
    vendor_id: Optional[UUID] = None  # Apply to specific vendor only


class CartApplyCouponResponse(BaseModel):
    """Schema for coupon application response."""
    success: bool
    coupon_code: str
    discount_amount: Decimal
    discount_type: str  # percentage, fixed_amount, free_delivery
    message: Optional[str] = None
    min_order_amount: Optional[Decimal] = None
    max_discount: Optional[Decimal] = None


class CartValidationResponse(BaseModel):
    """Schema for cart validation response."""
    is_valid: bool
    items: List[dict] = []  # item_id, is_valid, errors[]
    total_errors: int
    can_checkout: bool
