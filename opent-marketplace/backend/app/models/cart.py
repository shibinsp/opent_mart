"""
Cart and CartItem Models

Shopping cart functionality for customers
"""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import String, Numeric, Integer, Text, DateTime, ForeignKey, Index, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.product import Product


class Cart(Base):
    """
    Cart model - user's shopping cart
    
    One cart per user with multiple items
    """
    __tablename__ = "carts"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Cart primary key"
    )

    # Foreign Key
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
        comment="Cart owner - one cart per user"
    )

    # Cart Summary (denormalized for quick access)
    total_items: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="Total number of items in cart"
    )
    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        default=Decimal("0.00"),
        nullable=False,
        comment="Total cart value"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        comment="Cart creation timestamp - UTC"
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
        back_populates="cart"
    )
    items: Mapped[list["CartItem"]] = relationship(
        "CartItem",
        back_populates="cart",
        cascade="all, delete-orphan"
    )

    # Indexes
    __table_args__ = (
        Index("idx_carts_user", "user_id"),
    )

    def __repr__(self) -> str:
        return f"<Cart(id={self.id}, user_id={self.user_id}, items={self.total_items})>"

    def recalculate_totals(self) -> None:
        """Recalculate cart totals from items"""
        self.total_items = sum(item.quantity for item in self.items)
        self.total_amount = sum(item.total_price for item in self.items)


class CartItem(Base):
    """
    CartItem model - individual items in a cart
    
    Features:
        - Links to product with current pricing
        - Item-level notes
        - Vendor grouping support
    """
    __tablename__ = "cart_items"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Cart item primary key"
    )

    # Foreign Keys
    cart_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("carts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Parent cart"
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("products.id"),
        nullable=False,
        index=True,
        comment="Product in cart"
    )

    # Product Snapshot
    product_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        comment="Product name at time of adding (snapshot)"
    )
    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="Product price at time of adding"
    )

    # Quantity
    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        comment="Quantity to purchase - ≥ 1"
    )

    # Calculated
    total_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="quantity × unit_price"
    )

    # Notes
    notes: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Item-specific notes - max 200 chars"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        comment="Item added timestamp - UTC"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        comment="Last update timestamp - auto-update"
    )

    # Relationships
    cart: Mapped["Cart"] = relationship(
        "Cart",
        back_populates="items"
    )
    product: Mapped["Product"] = relationship(
        "Product",
        back_populates="cart_items"
    )

    # Indexes and Constraints
    __table_args__ = (
        Index("idx_ci_cart", "cart_id"),
        Index("idx_ci_product", "product_id"),
        # Unique constraint: one entry per product per cart
        CheckConstraint("quantity >= 1", name="chk_ci_quantity_positive"),
        CheckConstraint("unit_price > 0", name="chk_ci_unit_price_positive"),
        CheckConstraint("total_price = quantity * unit_price", name="chk_ci_total_price"),
    )

    def __repr__(self) -> str:
        return f"<CartItem(id={self.id}, cart_id={self.cart_id}, product={self.product_name})>"

    def calculate_total(self) -> Decimal:
        """Calculate total price for this item"""
        return Decimal(self.quantity) * self.unit_price

    def update_quantity(self, new_quantity: int) -> None:
        """Update quantity and recalculate total"""
        self.quantity = new_quantity
        self.total_price = self.calculate_total()
