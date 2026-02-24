"""
Order Model

Customer orders with full lifecycle tracking
"""

import uuid
from datetime import datetime
from decimal import Decimal
from enum import Enum as PyEnum
from typing import TYPE_CHECKING, Optional, Any

from sqlalchemy import String, Numeric, DateTime, Enum, ForeignKey, Index, CheckConstraint, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.vendor import Vendor
    from app.models.order_item import OrderItem
    from app.models.review import Review


class OrderStatus(str, PyEnum):
    """Order lifecycle states"""
    PENDING = "pending"
    ACCEPTED = "accepted"
    PREPARING = "preparing"
    READY = "ready"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class PaymentMethod(str, PyEnum):
    """Payment options"""
    UPI = "upi"
    CARD = "card"
    WALLET = "wallet"
    COD = "cod"


class PaymentStatus(str, PyEnum):
    """Payment lifecycle states"""
    PENDING = "pending"
    AUTHORIZED = "authorized"
    CAPTURED = "captured"
    FAILED = "failed"
    REFUNDED = "refunded"


class Order(Base):
    """
    Order model - customer purchase orders
    
    Lifecycle:
        pending → accepted → preparing → ready → out_for_delivery → delivered
              ↳ cancelled
              ↳ refunded
    
    Features:
        - Denormalized delivery address snapshot
        - OTP verification for delivery
        - Idempotency key for duplicate prevention
    """
    __tablename__ = "orders"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Order primary key"
    )

    # Order Number (Human-readable)
    order_number: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False,
        index=True,
        comment="Human-readable order number - format: ORD-YYYYMMDD-XXXXX"
    )

    # Foreign Keys
    customer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True,
        comment="Customer who placed order"
    )
    vendor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("vendors.id"),
        nullable=False,
        index=True,
        comment="Vendor fulfilling order"
    )
    delivery_person_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
        index=True,
        comment="Assigned delivery staff - NULL until assigned"
    )

    # Status
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus, name="order_status"),
        nullable=False,
        default=OrderStatus.PENDING,
        index=True,
        comment="State machine transitions"
    )

    # Financials
    subtotal: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="Sum of item prices"
    )
    delivery_fee: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=Decimal("0.00"),
        comment="Delivery charge - may be free above threshold"
    )
    discount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=Decimal("0.00"),
        comment="Coupon/promo discount"
    )
    tax: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=Decimal("0.00"),
        comment="GST/tax amount - category-based tax rates"
    )
    total: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="Final amount: subtotal + delivery - discount + tax - recalculated on changes"
    )

    # Payment
    payment_method: Mapped[PaymentMethod] = mapped_column(
        Enum(PaymentMethod, name="payment_method"),
        nullable=False,
        comment="upi | card | wallet | cod"
    )
    payment_status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus, name="payment_status"),
        nullable=False,
        default=PaymentStatus.PENDING,
        index=True,
        comment="Separate from order status"
    )
    payment_id: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="Payment gateway transaction ID - from Razorpay/Stripe"
    )

    # Delivery
    delivery_address: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        comment="Snapshot of delivery address at order time - denormalized"
    )
    delivery_slot_start: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        comment="Delivery window start - UTC"
    )
    delivery_slot_end: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        comment="Delivery window end - UTC"
    )
    delivery_otp: Mapped[Optional[str]] = mapped_column(
        String(4),
        nullable=True,
        comment="4-digit OTP for delivery verification - generated when out for delivery"
    )
    customer_notes: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Special instructions from customer - max 500 chars"
    )

    # Timestamps
    placed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        index=True,
        comment="Order placement time - UTC"
    )
    accepted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Vendor acceptance time"
    )
    delivered_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Delivery completion time"
    )
    cancelled_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Cancellation time"
    )
    cancellation_reason: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Reason for cancellation"
    )

    # Idempotency
    idempotency_key: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="Prevents duplicate order submission - client-generated UUID"
    )

    # System Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        comment="UTC"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        comment="Auto-update"
    )

    # Relationships
    customer: Mapped["User"] = relationship(
        "User",
        foreign_keys=[customer_id],
        back_populates="customer_orders"
    )
    vendor: Mapped["Vendor"] = relationship(
        "Vendor",
        back_populates="orders"
    )
    delivery_person: Mapped[Optional["User"]] = relationship(
        "User",
        foreign_keys=[delivery_person_id],
        back_populates="delivery_orders"
    )
    items: Mapped[list["OrderItem"]] = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )
    review: Mapped[Optional["Review"]] = relationship(
        "Review",
        back_populates="order",
        uselist=False
    )

    # Indexes and Constraints
    __table_args__ = (
        Index("idx_orders_number", "order_number"),
        Index("idx_orders_customer", "customer_id"),
        Index("idx_orders_vendor", "vendor_id"),
        Index("idx_orders_delivery", "delivery_person_id"),
        Index("idx_orders_status", "status"),
        Index("idx_orders_payment", "payment_status"),
        Index("idx_orders_placed", "placed_at"),
        Index("idx_orders_idempotency", "idempotency_key"),
        CheckConstraint("subtotal >= 0", name="chk_subtotal_positive"),
        CheckConstraint("delivery_fee >= 0", name="chk_delivery_fee_positive"),
        CheckConstraint("discount >= 0", name="chk_discount_positive"),
        CheckConstraint("tax >= 0", name="chk_tax_positive"),
        CheckConstraint("total >= 0", name="chk_total_positive"),
        CheckConstraint("delivery_slot_end > delivery_slot_start", name="chk_delivery_slot"),
    )

    def __repr__(self) -> str:
        return f"<Order(id={self.id}, order_number={self.order_number}, status={self.status.value})>"

    def calculate_total(self) -> Decimal:
        """Recalculate total from components"""
        return self.subtotal + self.delivery_fee - self.discount + self.tax
