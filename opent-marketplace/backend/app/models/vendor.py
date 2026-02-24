"""
Vendor Model

Vendor profile linked to users with vendor role
"""

import uuid
from datetime import datetime
from decimal import Decimal
from enum import Enum as PyEnum
from typing import TYPE_CHECKING, Optional

from sqlalchemy import String, Text, Numeric, Integer, Boolean, DateTime, Enum, ForeignKey, Index, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.product import Product
    from app.models.order import Order
    from app.models.review import Review
    from app.models.vendor_schedule import VendorSchedule
    from app.models.delivery_slot import DeliverySlot
    from app.models.kyc_document import KYCDocument


class VendorStatus(str, PyEnum):
    """Vendor approval status"""
    PENDING = "pending"
    APPROVED = "approved"
    SUSPENDED = "suspended"
    REJECTED = "rejected"


class KYCStatus(str, PyEnum):
    """KYC verification status"""
    PENDING = "pending"
    SUBMITTED = "submitted"
    VERIFIED = "verified"
    REJECTED = "rejected"


class Vendor(Base):
    """
    Vendor model - shop/business profile
    
    Each vendor is linked to a user account with role='vendor'
    """
    __tablename__ = "vendors"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Vendor primary key"
    )

    # Foreign Key to User
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Link to user account"
    )

    # Business Information
    business_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        index=True,
        comment="Shop/business display name - full-text search index"
    )
    business_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="grocery | dairy | bakery | pharmacy | general"
    )
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Shop description for profile page - max 1000 chars"
    )
    shop_image_url: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        comment="Shop front photo URL - helps customer trust"
    )

    # Location (PostGIS ready)
    latitude: Mapped[Decimal] = mapped_column(
        Numeric(10, 8),
        nullable=False,
        comment="Shop GPS latitude"
    )
    longitude: Mapped[Decimal] = mapped_column(
        Numeric(11, 8),
        nullable=False,
        comment="Shop GPS longitude"
    )
    address: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Complete shop address"
    )
    pincode: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        index=True,
        comment="Area pincode - used for area-based search"
    )

    # Delivery Configuration
    delivery_radius_km: Mapped[Decimal] = mapped_column(
        Numeric(4, 2),
        nullable=False,
        default=Decimal("3.00"),
        comment="Maximum delivery distance in km - range: 0.5 to 10"
    )
    max_orders_per_slot: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=10,
        comment="Capacity limit per delivery slot - prevents overcommitment"
    )

    # Financial
    commission_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
        default=Decimal("10.00"),
        comment="Platform commission percentage - admin configurable"
    )

    # Ratings
    avg_rating: Mapped[Decimal] = mapped_column(
        Numeric(3, 2),
        nullable=False,
        default=Decimal("0.00"),
        comment="Average customer rating - computed from reviews"
    )
    total_reviews: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="Total review count - counter cache"
    )

    # Status
    status: Mapped[VendorStatus] = mapped_column(
        Enum(VendorStatus, name="vendor_status"),
        nullable=False,
        default=VendorStatus.PENDING,
        index=True,
        comment="pending | approved | suspended | rejected - only approved visible"
    )
    kyc_status: Mapped[KYCStatus] = mapped_column(
        Enum(KYCStatus, name="kyc_status"),
        nullable=False,
        default=KYCStatus.PENDING,
        comment="pending | submitted | verified | rejected"
    )
    is_online: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True,
        comment="Currently accepting orders - quick toggle for vendor"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        comment="Registration timestamp - UTC"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        comment="Last update timestamp - auto-update"
    )

    # Relationships
    user: Mapped["User"] = relationship(
        "User",
        back_populates="vendor_profile"
    )
    products: Mapped[list["Product"]] = relationship(
        "Product",
        back_populates="vendor",
        cascade="all, delete-orphan"
    )
    orders: Mapped[list["Order"]] = relationship(
        "Order",
        back_populates="vendor"
    )
    reviews: Mapped[list["Review"]] = relationship(
        "Review",
        back_populates="vendor"
    )
    schedules: Mapped[list["VendorSchedule"]] = relationship(
        "VendorSchedule",
        back_populates="vendor",
        cascade="all, delete-orphan"
    )
    delivery_slots: Mapped[list["DeliverySlot"]] = relationship(
        "DeliverySlot",
        back_populates="vendor",
        cascade="all, delete-orphan"
    )
    kyc_documents: Mapped[list["KYCDocument"]] = relationship(
        "KYCDocument",
        back_populates="vendor",
        cascade="all, delete-orphan"
    )

    # Indexes and Constraints
    __table_args__ = (
        Index("idx_vendors_user", "user_id"),
        Index("idx_vendors_name", "business_name"),
        Index("idx_vendors_pincode", "pincode"),
        Index("idx_vendors_status", "status"),
        Index("idx_vendors_online", "is_online"),
        # PostGIS spatial index for geo queries (production)
        # Index("idx_vendors_geo", "latitude", "longitude", postgresql_using="gist"),
        CheckConstraint("delivery_radius_km >= 0.5 AND delivery_radius_km <= 10", name="chk_delivery_radius"),
        CheckConstraint("max_orders_per_slot > 0", name="chk_max_orders_positive"),
        CheckConstraint("commission_rate >= 0 AND commission_rate <= 100", name="chk_commission_rate"),
        CheckConstraint("avg_rating >= 0 AND avg_rating <= 5", name="chk_avg_rating"),
        CheckConstraint("total_reviews >= 0", name="chk_total_reviews"),
    )

    def __repr__(self) -> str:
        return f"<Vendor(id={self.id}, business_name={self.business_name}, status={self.status.value})>"
