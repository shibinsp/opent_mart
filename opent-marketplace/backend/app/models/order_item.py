"""
OrderItem Model

Individual line items within an order
"""

import uuid
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import String, Numeric, Integer, Text, ForeignKey, Index, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.order import Order
    from app.models.product import Product


class OrderItem(Base):
    """
    OrderItem model - individual line items within an order
    
    Features:
        - Denormalized product name snapshot
        - Price snapshot at time of order
        - Item-level notes
    """
    __tablename__ = "order_items"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Line item primary key"
    )

    # Foreign Keys
    order_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Parent order"
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("products.id"),
        nullable=False,
        index=True,
        comment="Product ordered"
    )

    # Product Snapshot (denormalized)
    product_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        comment="Product name at time of order (snapshot)"
    )

    # Quantity and Pricing
    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="Quantity ordered - ≥ 1"
    )
    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="Price per unit at time of order - snapshot"
    )
    total_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="quantity × unit_price"
    )

    # Notes
    notes: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Item-specific notes from customer - max 200 chars"
    )

    # Relationships
    order: Mapped["Order"] = relationship(
        "Order",
        back_populates="items"
    )
    product: Mapped["Product"] = relationship(
        "Product",
        back_populates="order_items"
    )

    # Indexes and Constraints
    __table_args__ = (
        Index("idx_oi_order", "order_id"),
        Index("idx_oi_product", "product_id"),
        CheckConstraint("quantity >= 1", name="chk_quantity_positive"),
        CheckConstraint("unit_price > 0", name="chk_unit_price_positive"),
        CheckConstraint("total_price = quantity * unit_price", name="chk_total_price"),
    )

    def __repr__(self) -> str:
        return f"<OrderItem(id={self.id}, order_id={self.order_id}, product_name={self.product_name})>"

    @staticmethod
    def calculate_total_price(quantity: int, unit_price: Decimal) -> Decimal:
        """Calculate total price for an item"""
        return Decimal(quantity) * unit_price
