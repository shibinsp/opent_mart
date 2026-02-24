"""
Notification Model

User notifications for order updates, promotions, and alerts
"""

import uuid
from datetime import datetime
from enum import Enum as PyEnum
from typing import TYPE_CHECKING, Optional, Any

from sqlalchemy import String, Text, Boolean, DateTime, ForeignKey, Index, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class NotificationType(str, PyEnum):
    """Types of notifications"""
    # Order Notifications
    ORDER_PLACED = "order_placed"
    ORDER_ACCEPTED = "order_accepted"
    ORDER_PREPARING = "order_preparing"
    ORDER_READY = "order_ready"
    ORDER_OUT_FOR_DELIVERY = "order_out_for_delivery"
    ORDER_DELIVERED = "order_delivered"
    ORDER_CANCELLED = "order_cancelled"
    
    # Payment Notifications
    PAYMENT_SUCCESS = "payment_success"
    PAYMENT_FAILED = "payment_failed"
    REFUND_PROCESSED = "refund_processed"
    
    # Vendor Notifications
    NEW_ORDER = "new_order"
    LOW_STOCK = "low_stock"
    VENDOR_APPROVED = "vendor_approved"
    VENDOR_REJECTED = "vendor_rejected"
    
    # System Notifications
    PROMOTION = "promotion"
    SYSTEM_UPDATE = "system_update"
    
    # Delivery Notifications
    DELIVERY_ASSIGNED = "delivery_assigned"
    DELIVERY_COMPLETED = "delivery_completed"


class Notification(Base):
    """
    Notification model - user notifications
    
    Features:
        - Multiple notification types
        - Read/unread status
        - Deep linking support via data payload
        - Push, SMS, Email delivery tracking
    """
    __tablename__ = "notifications"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Notification primary key"
    )

    # Foreign Key
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Notification recipient"
    )

    # Notification Content
    type: Mapped[NotificationType] = mapped_column(
        SQLEnum(NotificationType, name="notification_type"),
        nullable=False,
        index=True,
        comment="Type of notification"
    )
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        comment="Notification title"
    )
    body: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Notification body/message"
    )
    image_url: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        comment="Optional notification image URL"
    )

    # Deep Link Data
    data: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSONB,
        nullable=True,
        comment="Additional data for deep linking - entity IDs, URLs, etc."
    )

    # Delivery Channels
    push_sent: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Push notification sent via FCM"
    )
    push_sent_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Push notification timestamp"
    )
    sms_sent: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="SMS sent via Twilio/MSG91"
    )
    sms_sent_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="SMS timestamp"
    )
    email_sent: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Email sent"
    )
    email_sent_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Email timestamp"
    )

    # Read Status
    is_read: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True,
        comment="User has read the notification"
    )
    read_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Read timestamp"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        comment="Notification creation timestamp - UTC"
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Notification expiry - for time-sensitive notifications"
    )

    # Relationships
    user: Mapped["User"] = relationship(
        "User",
        back_populates="notifications"
    )

    # Indexes
    __table_args__ = (
        Index("idx_notifications_user", "user_id"),
        Index("idx_notifications_type", "type"),
        Index("idx_notifications_read", "is_read"),
        Index("idx_notifications_created", "created_at"),
        # Composite index for fetching user's unread notifications
        Index("idx_notifications_user_read", "user_id", "is_read"),
    )

    def __repr__(self) -> str:
        return f"<Notification(id={self.id}, user_id={self.user_id}, type={self.type.value})>"

    def mark_as_read(self) -> None:
        """Mark notification as read"""
        if not self.is_read:
            self.is_read = True
            self.read_at = datetime.utcnow()

    @property
    def is_expired(self) -> bool:
        """Check if notification has expired"""
        if self.expires_at:
            return datetime.utcnow() > self.expires_at
        return False

    @property
    def delivery_status(self) -> dict:
        """Get delivery status summary"""
        return {
            "push": {
                "sent": self.push_sent,
                "at": self.push_sent_at
            },
            "sms": {
                "sent": self.sms_sent,
                "at": self.sms_sent_at
            },
            "email": {
                "sent": self.email_sent,
                "at": self.email_sent_at
            }
        }
