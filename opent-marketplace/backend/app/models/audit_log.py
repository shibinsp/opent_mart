"""
AuditLog Model

Comprehensive audit trail for all important actions
"""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional, Any

from sqlalchemy import String, Text, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class AuditLog(Base):
    """
    AuditLog model - comprehensive audit trail
    
    Tracks all important actions with before/after snapshots
    
    Entity Types:
        - product
        - order
        - vendor
        - price
    
    Actions:
        - create
        - update
        - delete
        - price_change
        - stock_change
    """
    __tablename__ = "audit_logs"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Log entry primary key"
    )

    # User who performed action
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True,
        comment="User who performed action"
    )

    # Entity Information
    entity_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
        comment="product | order | vendor | price"
    )
    entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        comment="ID of affected entity"
    )

    # Action Details
    action: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
        comment="create | update | delete | price_change | stock_change"
    )
    old_value: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSONB,
        nullable=True,
        comment="Previous state (for updates) - full JSON snapshot"
    )
    new_value: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSONB,
        nullable=True,
        comment="New state after change - full JSON snapshot"
    )

    # Request Context
    ip_address: Mapped[Optional[str]] = mapped_column(
        String(45),
        nullable=True,
        comment="Request IP address - IPv4 or IPv6"
    )
    user_agent: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Browser/device info"
    )

    # Timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        index=True,
        comment="Action timestamp - UTC, partition by month"
    )

    # Relationships
    user: Mapped["User"] = relationship(
        "User",
        back_populates="audit_logs"
    )

    # Indexes
    __table_args__ = (
        Index("idx_audit_user", "user_id"),
        Index("idx_audit_entity", "entity_type"),
        Index("idx_audit_action", "action"),
        Index("idx_audit_created", "created_at"),
        # Composite index for querying specific entity history
        Index("idx_audit_entity_lookup", "entity_type", "entity_id"),
    )

    def __repr__(self) -> str:
        return f"<AuditLog(id={self.id}, entity_type={self.entity_type}, action={self.action})>"
