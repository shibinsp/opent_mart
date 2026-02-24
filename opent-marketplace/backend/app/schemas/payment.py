"""
Payment schemas for Opent hyperlocal marketplace.
"""
from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PaymentMethod:
    """Payment method constants."""
    UPI = "upi"
    CARD = "card"
    WALLET = "wallet"
    COD = "cod"
    NETBANKING = "netbanking"


class PaymentStatus:
    """Payment status constants."""
    PENDING = "pending"
    AUTHORIZED = "authorized"
    CAPTURED = "captured"
    FAILED = "failed"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"


class PaymentBase(BaseModel):
    """Base schema for payment."""
    order_id: UUID
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    method: str = Field(..., pattern=r"^(upi|card|wallet|cod|netbanking)$")
    currency: str = Field(default="INR", max_length=3)


class PaymentCreate(PaymentBase):
    """Schema for creating a payment."""
    metadata: Optional[Dict[str, Any]] = None


class PaymentUpdate(BaseModel):
    """Schema for updating payment status."""
    status: str = Field(..., pattern=r"^(pending|authorized|captured|failed|refunded|partially_refunded)$")
    gateway_payment_id: Optional[str] = None
    gateway_response: Optional[Dict[str, Any]] = None
    failure_reason: Optional[str] = None


class PaymentInDB(PaymentBase):
    """Schema for payment as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: str
    gateway_payment_id: Optional[str] = None
    gateway_order_id: Optional[str] = None
    gateway_response: Optional[Dict[str, Any]] = None
    failure_reason: Optional[str] = None
    captured_at: Optional[datetime] = None
    refunded_at: Optional[datetime] = None
    refund_amount: Decimal = Decimal("0.00")
    created_at: datetime
    updated_at: datetime


class PaymentResponse(PaymentInDB):
    """Schema for payment API response."""
    receipt_url: Optional[str] = None
    can_retry: bool = False


class PaymentListResponse(BaseModel):
    """Schema for paginated payment list response."""
    model_config = ConfigDict(from_attributes=True)

    items: List[PaymentResponse]
    total: int
    page: int
    page_size: int
    pages: int


class PaymentInitiateRequest(BaseModel):
    """Schema for initiating a payment."""
    order_id: UUID
    method: str = Field(..., pattern=r"^(upi|card|wallet|cod|netbanking)$")
    upi_id: Optional[str] = Field(None, max_length=100)  # For UPI payments
    card_token: Optional[str] = None  # For saved cards
    save_card: bool = False


class PaymentInitiateResponse(BaseModel):
    """Schema for payment initiation response."""
    payment_id: UUID
    order_id: UUID
    amount: Decimal
    currency: str
    status: str
    checkout_url: Optional[str] = None  # For redirect-based payments
    payment_data: Optional[Dict[str, Any]] = None  # For SDK-based payments


class PaymentVerifyRequest(BaseModel):
    """Schema for verifying payment (webhook/redirect)."""
    payment_id: UUID
    gateway_payment_id: str
    signature: Optional[str] = None


class PaymentRefundRequest(BaseModel):
    """Schema for requesting a refund."""
    payment_id: UUID
    amount: Optional[Decimal] = Field(None, gt=0, decimal_places=2)  # None for full refund
    reason: str = Field(..., min_length=5, max_length=500)


class PaymentRefundResponse(BaseModel):
    """Schema for refund response."""
    refund_id: UUID
    payment_id: UUID
    amount: Decimal
    status: str
    refunded_at: Optional[datetime] = None


class PaymentGatewayWebhook(BaseModel):
    """Schema for payment gateway webhook payload."""
    event: str
    payload: Dict[str, Any]
    signature: str


class Settlement(BaseModel):
    """Schema for vendor settlement."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    vendor_id: UUID
    amount: Decimal
    commission_deducted: Decimal
    net_amount: Decimal
    status: str = Field(..., pattern=r"^(pending|processing|completed|failed)$")
    transaction_id: Optional[str] = None
    settled_at: Optional[datetime] = None
    created_at: datetime


class SettlementListResponse(BaseModel):
    """Schema for paginated settlement list response."""
    model_config = ConfigDict(from_attributes=True)

    items: List[Settlement]
    total: int
    page: int
    page_size: int
    pages: int
    total_settled: Decimal
    total_pending: Decimal


class CODCollectionRequest(BaseModel):
    """Schema for recording COD collection."""
    order_id: UUID
    amount_collected: Decimal = Field(..., gt=0, decimal_places=2)
    delivery_person_id: UUID


class CODCollectionResponse(BaseModel):
    """Schema for COD collection response."""
    collection_id: UUID
    order_id: UUID
    amount_collected: Decimal
    collected_at: datetime
    receipt_number: str
