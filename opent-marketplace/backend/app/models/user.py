"""
User Model

Base user model for all roles: customer, vendor, delivery, admin
"""

import uuid
from datetime import datetime
from enum import Enum as PyEnum
from typing import TYPE_CHECKING, Optional

from sqlalchemy import String, Boolean, DateTime, Enum, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.vendor import Vendor
    from app.models.order import Order
    from app.models.review import Review
    from app.models.audit_log import AuditLog
    from app.models.address import Address
    from app.models.kyc_document import KYCDocument
    from app.models.cart import Cart
    from app.models.notification import Notification


class UserRole(str, PyEnum):
    """User roles for RBAC"""
    CUSTOMER = "customer"
    VENDOR = "vendor"
    DELIVERY = "delivery"
    ADMIN = "admin"


class User(Base):
    """
    User model - base entity for all platform users
    
    Roles:
        - customer: Can browse, order, review
        - vendor: Can manage shop, products, orders
        - delivery: Can accept and complete deliveries
        - admin: Platform administration
    """
    __tablename__ = "users"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Primary key, auto-generated UUID"
    )

    # Contact Information
    phone: Mapped[str] = mapped_column(
        String(15),
        unique=True,
        nullable=False,
        index=True,
        comment="User phone number with country code"
    )
    email: Mapped[Optional[str]] = mapped_column(
        String(255),
        unique=True,
        nullable=True,
        index=True,
        comment="User email address - optional"
    )

    # Authentication
    password_hash: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        comment="Bcrypt hashed password - NULL if phone-only auth"
    )

    # Profile
    full_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="User full name - min 2 chars"
    )
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role"),
        nullable=False,
        index=True,
        comment="customer | vendor | delivery | admin"
    )
    avatar_url: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        comment="Profile picture URL in S3/MinIO"
    )

    # Status Flags
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Soft delete / deactivation flag"
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Phone/email verified - required before placing orders"
    )

    # Timestamps
    last_login_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Last login timestamp - UTC"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        comment="Account creation timestamp - UTC"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        comment="Last update timestamp - auto-update"
    )

    # Relationships
    vendor_profile: Mapped[Optional["Vendor"]] = relationship(
        "Vendor",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )
    customer_orders: Mapped[list["Order"]] = relationship(
        "Order",
        foreign_keys="Order.customer_id",
        back_populates="customer"
    )
    delivery_orders: Mapped[list["Order"]] = relationship(
        "Order",
        foreign_keys="Order.delivery_person_id",
        back_populates="delivery_person"
    )
    reviews: Mapped[list["Review"]] = relationship(
        "Review",
        back_populates="customer"
    )
    audit_logs: Mapped[list["AuditLog"]] = relationship(
        "AuditLog",
        back_populates="user"
    )
    addresses: Mapped[list["Address"]] = relationship(
        "Address",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    kyc_documents: Mapped[list["KYCDocument"]] = relationship(
        "KYCDocument",
        foreign_keys="KYCDocument.user_id",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    cart: Mapped[Optional["Cart"]] = relationship(
        "Cart",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )
    notifications: Mapped[list["Notification"]] = relationship(
        "Notification",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    # Indexes
    __table_args__ = (
        Index("idx_users_phone", "phone"),
        Index("idx_users_email", "email"),
        Index("idx_users_role", "role"),
    )

    def update_last_login(self) -> None:
        """Update the last login timestamp."""
        self.last_login_at = datetime.utcnow()

    def __repr__(self) -> str:
        return f"<User(id={self.id}, phone={self.phone}, role={self.role.value})>"
