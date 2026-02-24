"""
Product Model

Products offered by vendors
"""

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import String, Text, Numeric, Integer, Boolean, Date, DateTime, ForeignKey, Index, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.vendor import Vendor
    from app.models.category import Category
    from app.models.order_item import OrderItem
    from app.models.cart import CartItem


class Product(Base):
    """
    Product model - items offered by vendors
    
    Features:
        - Stock management with low stock alerts
        - Expiry tracking for perishables
        - Barcode support for scanning
        - Price transparency with MRP
    """
    __tablename__ = "products"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Product primary key"
    )

    # Foreign Keys
    vendor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("vendors.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Owning vendor"
    )
    category_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("categories.id"),
        nullable=False,
        index=True,
        comment="Product category"
    )

    # Product Information
    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        index=True,
        comment="Product display name - full-text search, trigram index"
    )
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Product description - max 2000 chars"
    )
    image_url: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        comment="Primary product image URL - stored in S3/MinIO, served via CDN"
    )

    # Pricing
    mrp: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="Maximum retail price - for price transparency"
    )
    selling_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        index=True,
        comment="Actual selling price - must be ≤ MRP"
    )
    unit: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="Unit of measurement (kg, litre, piece, pack)"
    )

    # Inventory
    stock_quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="Available stock count - 0 = out of stock"
    )
    low_stock_threshold: Mapped[int] = mapped_column(
        Integer,
        default=5,
        nullable=False,
        comment="Alert when stock falls below this - push notification triggered"
    )

    # Status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        index=True,
        comment="Product visible to customers - vendor can toggle"
    )

    # Perishables
    expiry_date: Mapped[Optional[date]] = mapped_column(
        Date,
        nullable=True,
        index=True,
        comment="Expiry date for perishables - auto-delist before expiry"
    )

    # Barcode
    barcode: Mapped[Optional[str]] = mapped_column(
        String(50),
        unique=True,
        nullable=True,
        index=True,
        comment="Product barcode (EAN/UPC) - for barcode scanning"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        comment="UTC"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        comment="Auto-update"
    )

    # Relationships
    vendor: Mapped["Vendor"] = relationship(
        "Vendor",
        back_populates="products"
    )
    category: Mapped["Category"] = relationship(
        "Category",
        back_populates="products"
    )
    order_items: Mapped[list["OrderItem"]] = relationship(
        "OrderItem",
        back_populates="product"
    )
    cart_items: Mapped[list["CartItem"]] = relationship(
        "CartItem",
        back_populates="product",
        cascade="all, delete-orphan"
    )

    # Indexes and Constraints
    __table_args__ = (
        Index("idx_products_vendor", "vendor_id"),
        Index("idx_products_category", "category_id"),
        Index("idx_products_name", "name"),
        Index("idx_products_price", "selling_price"),
        Index("idx_products_active", "is_active"),
        Index("idx_products_expiry", "expiry_date"),
        Index("idx_products_barcode", "barcode"),
        CheckConstraint("selling_price > 0", name="chk_selling_price_positive"),
        CheckConstraint("selling_price <= mrp", name="chk_selling_price_le_mrp"),
        CheckConstraint("stock_quantity >= 0", name="chk_stock_quantity"),
        CheckConstraint("low_stock_threshold >= 0", name="chk_low_stock_threshold"),
    )

    def __repr__(self) -> str:
        return f"<Product(id={self.id}, name={self.name}, vendor_id={self.vendor_id})>"

    @property
    def is_low_stock(self) -> bool:
        """Check if product stock is below threshold"""
        return self.stock_quantity <= self.low_stock_threshold

    @property
    def discount_percentage(self) -> Decimal:
        """Calculate discount percentage from MRP"""
        if self.mrp > 0:
            return Decimal("100") * (self.mrp - self.selling_price) / self.mrp
        return Decimal("0")
