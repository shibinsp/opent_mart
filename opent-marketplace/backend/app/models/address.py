"""
Address Model

User delivery addresses
"""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import String, Text, Numeric, Boolean, DateTime, ForeignKey, Index, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class Address(Base):
    """
    Address model - user delivery addresses
    
    Features:
        - GPS coordinates for accurate delivery
        - Default address flag
        - Label for easy identification (Home, Work, etc.)
    """
    __tablename__ = "addresses"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Address primary key"
    )

    # Foreign Key
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Address owner"
    )

    # Label
    label: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
        comment="Address label - Home, Work, Other"
    )

    # Contact Information
    recipient_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Name of recipient"
    )
    phone: Mapped[Optional[str]] = mapped_column(
        String(15),
        nullable=True,
        comment="Contact phone for this address"
    )

    # Address Details
    address_line1: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Street address, house number"
    )
    address_line2: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        comment="Apartment, suite, building, floor"
    )
    landmark: Mapped[Optional[str]] = mapped_column(
        String(200),
        nullable=True,
        comment="Nearby landmark for easier location"
    )
    city: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="City name"
    )
    state: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="State/Province"
    )
    pincode: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        index=True,
        comment="Postal/PIN code"
    )

    # Location (PostGIS ready)
    latitude: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 8),
        nullable=True,
        comment="Address GPS latitude"
    )
    longitude: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(11, 8),
        nullable=True,
        comment="Address GPS longitude"
    )

    # Status
    is_default: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Default delivery address for user"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        comment="Address creation timestamp - UTC"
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
        back_populates="addresses"
    )

    # Indexes and Constraints
    __table_args__ = (
        Index("idx_addresses_user", "user_id"),
        Index("idx_addresses_pincode", "pincode"),
        # PostGIS spatial index for geo queries (production)
        # Index("idx_addresses_geo", "latitude", "longitude", postgresql_using="gist"),
        CheckConstraint(
            "latitude IS NULL OR (latitude >= -90 AND latitude <= 90)",
            name="chk_latitude_range"
        ),
        CheckConstraint(
            "longitude IS NULL OR (longitude >= -180 AND longitude <= 180)",
            name="chk_longitude_range"
        ),
    )

    def __repr__(self) -> str:
        return f"<Address(id={self.id}, user_id={self.user_id}, label={self.label})>"

    def to_dict(self) -> dict:
        """Convert address to dictionary format (for order snapshot)"""
        return {
            "recipient_name": self.recipient_name,
            "phone": self.phone,
            "address_line1": self.address_line1,
            "address_line2": self.address_line2,
            "landmark": self.landmark,
            "city": self.city,
            "state": self.state,
            "pincode": self.pincode,
            "latitude": str(self.latitude) if self.latitude else None,
            "longitude": str(self.longitude) if self.longitude else None,
        }
