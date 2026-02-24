"""
Order schemas for Opent hyperlocal marketplace.
"""
from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .address import AddressSnapshot
from .order_item import OrderItemCreate, OrderItemResponse


class OrderStatus:
    """Order status constants."""
    PENDING = "pending"
    ACCEPTED = "accepted"
    PREPARING = "preparing"
    READY = "ready"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class PaymentStatus:
    """Payment status constants."""
    PENDING = "pending"
    AUTHORIZED = "authorized"
    CAPTURED = "captured"
    FAILED = "failed"
    REFUNDED = "refunded"


class PaymentMethod:
    """Payment method constants."""
    UPI = "upi"
    CARD = "card"
    WALLET = "wallet"
    COD = "cod"


class OrderBase(BaseModel):
    """Base schema with common order fields."""
    vendor_id: UUID
    delivery_address: AddressSnapshot
    delivery_slot_start: datetime
    delivery_slot_end: datetime
    customer_notes: Optional[str] = Field(None, max_length=500)
    payment_method: str = Field(..., pattern=r"^(upi|card|wallet|cod)$")

    @field_validator("delivery_slot_end")
    @classmethod
    def validate_delivery_slot(cls, v: datetime, info) -> datetime:
        """Ensure delivery slot end is after start."""
        start = info.data.get("delivery_slot_start")
        if start is not None and v <= start:
            raise ValueError("delivery_slot_end must be after delivery_slot_start")
        return v


class OrderCreate(OrderBase):
    """Schema for creating an order."""
    items: List[OrderItemCreate] = Field(..., min_length=1)
    coupon_code: Optional[str] = Field(None, max_length=50)
    idempotency_key: str = Field(..., min_length=10, max_length=50)


class OrderUpdate(BaseModel):
    """Schema for updating an order (limited fields)."""
    customer_notes: Optional[str] = Field(None, max_length=500)
    delivery_slot_start: Optional[datetime] = None
    delivery_slot_end: Optional[datetime] = None


class OrderStatusUpdate(BaseModel):
    """Schema for updating order status."""
    status: str = Field(..., pattern=r"^(pending|accepted|preparing|ready|out_for_delivery|delivered|cancelled|refunded)$")
    reason: Optional[str] = Field(None, max_length=500)


class OrderInDB(OrderBase):
    """Schema for order as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    order_number: str = Field(..., max_length=20)
    customer_id: UUID
    delivery_person_id: Optional[UUID] = None
    status: str
    subtotal: Decimal
    delivery_fee: Decimal = Decimal("0.00")
    discount: Decimal = Decimal("0.00")
    tax: Decimal = Decimal("0.00")
    total: Decimal
    payment_status: str
    payment_id: Optional[str] = Field(None, max_length=100)
    delivery_otp: Optional[str] = Field(None, max_length=4)
    placed_at: datetime
    accepted_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    cancellation_reason: Optional[str] = None
    idempotency_key: str
    created_at: datetime
    updated_at: datetime


class OrderResponse(OrderInDB):
    """Schema for order API response."""
    items: List[OrderItemResponse]
    vendor_name: Optional[str] = None
    vendor_phone: Optional[str] = None
    customer_name: Optional[str] = None
    delivery_person_name: Optional[str] = None
    delivery_person_phone: Optional[str] = None
    can_cancel: bool = False
    can_track: bool = False
    estimated_delivery_time: Optional[datetime] = None


class OrderListResponse(BaseModel):
    """Schema for paginated order list response."""
    model_config = ConfigDict(from_attributes=True)

    items: List[OrderResponse]
    total: int
    page: int
    page_size: int
    pages: int


class OrderPreviewRequest(BaseModel):
    """Schema for order preview (before placing)."""
    vendor_id: UUID
    items: List[OrderItemCreate] = Field(..., min_length=1)
    delivery_address_id: UUID
    coupon_code: Optional[str] = Field(None, max_length=50)


class OrderPreviewResponse(BaseModel):
    """Schema for order preview response."""
    items: List[OrderItemResponse]
    subtotal: Decimal
    delivery_fee: Decimal
    discount: Decimal
    tax: Decimal
    total: Decimal
    coupon_applied: Optional[str] = None
    coupon_discount: Decimal = Decimal("0.00")
    savings: Decimal = Decimal("0.00")
    is_valid: bool
    errors: List[str] = []


class DeliveryOTPVerify(BaseModel):
    """Schema for verifying delivery OTP."""
    otp: str = Field(..., min_length=4, max_length=4, pattern=r"^\d{4}$")
    photo_proof_url: Optional[str] = Field(None, max_length=500)


class OrderTrackingResponse(BaseModel):
    """Schema for order tracking response."""
    order_id: UUID
    order_number: str
    status: str
    status_display: str
    placed_at: datetime
    accepted_at: Optional[datetime] = None
    preparing_at: Optional[datetime] = None
    ready_at: Optional[datetime] = None
    out_for_delivery_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    estimated_delivery: Optional[datetime] = None
    current_location: Optional[dict] = None  # lat, lng for live tracking
    delivery_person: Optional[dict] = None  # name, phone, vehicle
    timeline: List[dict] = []  # status history


class OrderCancellationRequest(BaseModel):
    """Schema for order cancellation request."""
    reason: str = Field(..., min_length=5, max_length=500)
    cancelled_by: str = Field(..., pattern=r"^(customer|vendor|system)$")


class OrderRejectionRequest(BaseModel):
    """Schema for vendor rejecting an order."""
    reason: str = Field(..., min_length=5, max_length=500)


class OrderAcceptRequest(BaseModel):
    """Schema for vendor accepting an order."""
    estimated_ready_time: Optional[datetime] = None


class OrderAssignDeliveryRequest(BaseModel):
    """Schema for assigning delivery person to order."""
    delivery_person_id: UUID


class OrderFilterParams(BaseModel):
    """Schema for order filter parameters."""
    status: Optional[str] = Field(None, pattern=r"^(pending|accepted|preparing|ready|out_for_delivery|delivered|cancelled|refunded)$")
    vendor_id: Optional[UUID] = None
    customer_id: Optional[UUID] = None
    delivery_person_id: Optional[UUID] = None
    from_date: Optional[datetime] = None
    to_date: Optional[datetime] = None
    payment_status: Optional[str] = Field(None, pattern=r"^(pending|authorized|captured|failed|refunded)$")
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class OrderReorderRequest(BaseModel):
    """Schema for reordering from a previous order."""
    order_id: UUID
    skip_unavailable: bool = True


class OrderReorderResponse(BaseModel):
    """Schema for reorder response."""
    new_order_id: Optional[UUID] = None
    items_added: int
    items_unavailable: List[dict] = []
    cart_id: Optional[UUID] = None
