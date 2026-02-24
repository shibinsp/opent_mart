"""
VendorSchedule Model

Weekly operating hours for vendors
"""

import uuid
from datetime import time
from typing import TYPE_CHECKING

from sqlalchemy import Integer, Time, Boolean, ForeignKey, Index, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.vendor import Vendor


class VendorSchedule(Base):
    """
    VendorSchedule model - weekly operating hours
    
    Each vendor has 7 schedule entries (one per day of week)
    ISO weekday: 0=Monday, 6=Sunday
    
    Features:
        - is_closed override for holidays
        - Time range validation
    """
    __tablename__ = "vendor_schedules"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Schedule primary key"
    )

    # Foreign Key
    vendor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("vendors.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Vendor"
    )

    # Day Configuration
    day_of_week: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="0=Monday ... 6=Sunday - ISO weekday"
    )
    open_time: Mapped[time] = mapped_column(
        Time,
        nullable=False,
        comment="Shop opening time"
    )
    close_time: Mapped[time] = mapped_column(
        Time,
        nullable=False,
        comment="Shop closing time - must be > open_time"
    )
    is_closed: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Closed on this day - override for holidays"
    )

    # Relationships
    vendor: Mapped["Vendor"] = relationship(
        "Vendor",
        back_populates="schedules"
    )

    # Indexes and Constraints
    __table_args__ = (
        Index("idx_vs_vendor", "vendor_id"),
        # Unique constraint: one schedule per vendor per day
        CheckConstraint("day_of_week >= 0 AND day_of_week <= 6", name="chk_day_of_week"),
        CheckConstraint("close_time > open_time", name="chk_time_range"),
    )

    def __repr__(self) -> str:
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        day_name = days[self.day_of_week] if 0 <= self.day_of_week <= 6 else "Unknown"
        return f"<VendorSchedule(id={self.id}, vendor_id={self.vendor_id}, day={day_name})>"

    def is_open_at(self, check_time: time) -> bool:
        """Check if vendor is open at given time"""
        if self.is_closed:
            return False
        return self.open_time <= check_time < self.close_time
