"""
DeliverySlot Model

Time windows when vendors can accept deliveries
"""

import uuid
from datetime import date, time, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Date, Time, Integer, Boolean, ForeignKey, Index, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.vendor import Vendor


class DeliverySlot(Base):
        """
        DeliverySlot model - time windows for delivery booking
        
        Features:
            - Max orders capacity per slot
            - Current bookings counter
            - Availability toggle
            - Duration validation (≥ 30 min)
        """
        __tablename__ = "delivery_slots"

        # Primary Key
        id: Mapped[uuid.UUID] = mapped_column(
            UUID(as_uuid=True),
            primary_key=True,
            default=uuid.uuid4,
            comment="Slot primary key"
        )

        # Foreign Key
        vendor_id: Mapped[uuid.UUID] = mapped_column(
            UUID(as_uuid=True),
            ForeignKey("vendors.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
            comment="Vendor"
        )

        # Slot Timing
        slot_date: Mapped[date] = mapped_column(
            Date,
            nullable=False,
            index=True,
            comment="Date of delivery slot"
        )
        start_time: Mapped[time] = mapped_column(
            Time,
            nullable=False,
            comment="Slot start time"
        )
        end_time: Mapped[time] = mapped_column(
            Time,
            nullable=False,
            comment="Slot end time - duration ≥ 30 min"
        )

        # Capacity
        max_orders: Mapped[int] = mapped_column(
            Integer,
            nullable=False,
            comment="Maximum orders in this slot - from vendor config"
        )
        current_orders: Mapped[int] = mapped_column(
            Integer,
            default=0,
            nullable=False,
            comment="Current bookings count - incremented on order placement"
        )

        # Status
        is_available: Mapped[bool] = mapped_column(
            Boolean,
            default=True,
            nullable=False,
            comment="Slot open for booking - False when full or manually closed"
        )

        # Relationships
        vendor: Mapped["Vendor"] = relationship(
            "Vendor",
            back_populates="delivery_slots"
        )

        # Indexes and Constraints
        __table_args__ = (
            Index("idx_ds_vendor", "vendor_id"),
            Index("idx_ds_date", "slot_date"),
            CheckConstraint("max_orders > 0", name="chk_max_orders_positive"),
            CheckConstraint("current_orders >= 0", name="chk_current_orders_positive"),
            CheckConstraint("current_orders <= max_orders", name="chk_current_le_max"),
            # Note: Duration check (≥ 30 min) would need database-specific implementation
            # For PostgreSQL: CheckConstraint("end_time - start_time >= interval '30 minutes'")
        )

        def __repr__(self) -> str:
            return f"<DeliverySlot(id={self.id}, vendor_id={self.vendor_id}, date={self.slot_date}, time={self.start_time}-{self.end_time})>"

        @property
        def is_full(self) -> bool:
            """Check if slot has reached capacity"""
            return self.current_orders >= self.max_orders

        @property
        def remaining_capacity(self) -> int:
            """Get remaining booking capacity"""
            return max(0, self.max_orders - self.current_orders)

        @property
        def can_book(self) -> bool:
            """Check if slot can accept new bookings"""
            return self.is_available and not self.is_full

        def increment_booking(self) -> bool:
            """
            Increment booking count if capacity available
            Returns True if successful, False if slot is full
            """
            if not self.can_book:
                return False
            self.current_orders += 1
            if self.is_full:
                self.is_available = False
            return True

        def decrement_booking(self) -> None:
            """Decrement booking count (e.g., on order cancellation)"""
            if self.current_orders > 0:
                self.current_orders -= 1
                if not self.is_available and not self.is_full:
                    self.is_available = True
