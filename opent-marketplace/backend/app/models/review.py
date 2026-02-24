"""
Review Model

Customer reviews for completed orders
"""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Integer, Text, DateTime, ForeignKey, Index, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.vendor import Vendor
    from app.models.order import Order


class Review(Base):
    """
    Review model - customer feedback on orders
    
    Features:
        - One review per order (unique constraint on order_id)
        - Separate vendor and delivery ratings
        - Profanity filtered review text
    """
    __tablename__ = "reviews"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Review primary key"
    )

    # Foreign Keys
    order_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("orders.id"),
        nullable=False,
        unique=True,
        index=True,
        comment="One review per order"
    )
    customer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True,
        comment="Reviewer"
    )
    vendor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("vendors.id"),
        nullable=False,
        index=True,
        comment="Reviewed vendor"
    )

    # Ratings
    rating: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="1-5 star rating - CHECK: 1 ≤ rating ≤ 5"
    )
    delivery_rating: Mapped[int] = mapped_column(
        Integer,
        nullable=True,
        comment="1-5 delivery experience - separate from vendor rating"
    )

    # Review Text
    review_text: Mapped[str] = mapped_column(
        Text,
        nullable=True,
        comment="Written review - max 500 chars, profanity filtered"
    )

    # Timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        comment="Review timestamp - UTC"
    )

    # Relationships
    order: Mapped["Order"] = relationship(
        "Order",
        back_populates="review"
    )
    customer: Mapped["User"] = relationship(
        "User",
        back_populates="reviews"
    )
    vendor: Mapped["Vendor"] = relationship(
        "Vendor",
        back_populates="reviews"
    )

    # Indexes and Constraints
    __table_args__ = (
        Index("idx_reviews_order", "order_id"),
        Index("idx_reviews_customer", "customer_id"),
        Index("idx_reviews_vendor", "vendor_id"),
        CheckConstraint("rating >= 1 AND rating <= 5", name="chk_rating_range"),
        CheckConstraint("delivery_rating IS NULL OR (delivery_rating >= 1 AND delivery_rating <= 5)", name="chk_delivery_rating_range"),
    )

    def __repr__(self) -> str:
        return f"<Review(id={self.id}, order_id={self.order_id}, rating={self.rating})>"
