"""
Product schemas for Opent hyperlocal marketplace.
"""
from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProductVariantBase(BaseModel):
    """Base schema for product variant."""
    name: str = Field(..., min_length=1, max_length=100, description="Variant name (e.g., '500g', '1kg')")
    sku: Optional[str] = Field(None, max_length=50, description="Stock keeping unit")
    mrp: Decimal = Field(..., gt=0, decimal_places=2)
    selling_price: Decimal = Field(..., gt=0, decimal_places=2)
    stock_quantity: int = Field(default=0, ge=0)
    unit: str = Field(..., max_length=20, description="Unit of measurement (kg, litre, piece, pack)")
    is_default: bool = False
    sort_order: int = Field(default=0, ge=0)

    @field_validator("selling_price")
    @classmethod
    def validate_selling_price(cls, v: Decimal, info) -> Decimal:
        """Ensure selling price does not exceed MRP."""
        mrp = info.data.get("mrp")
        if mrp is not None and v > mrp:
            raise ValueError("selling_price must not exceed mrp")
        return v


class ProductVariantCreate(ProductVariantBase):
    """Schema for creating product variant."""
    pass


class ProductVariantUpdate(BaseModel):
    """Schema for updating product variant."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    sku: Optional[str] = Field(None, max_length=50)
    mrp: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    selling_price: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    stock_quantity: Optional[int] = Field(None, ge=0)
    unit: Optional[str] = Field(None, max_length=20)
    is_default: Optional[bool] = None
    sort_order: Optional[int] = Field(None, ge=0)


class ProductVariantInDB(ProductVariantBase):
    """Schema for product variant as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_id: UUID
    created_at: datetime
    updated_at: datetime


class ProductVariantResponse(ProductVariantInDB):
    """Schema for product variant API response."""
    is_available: bool = True


class ProductBase(BaseModel):
    """Base schema with common product fields."""
    name: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    image_url: str = Field(..., max_length=500)
    category_id: UUID
    mrp: Decimal = Field(..., gt=0, decimal_places=2)
    selling_price: Decimal = Field(..., gt=0, decimal_places=2)
    unit: str = Field(..., max_length=20)
    stock_quantity: int = Field(default=0, ge=0)
    low_stock_threshold: int = Field(default=5, ge=0)
    is_active: bool = True
    barcode: Optional[str] = Field(None, max_length=50)
    expiry_date: Optional[date] = None

    @field_validator("selling_price")
    @classmethod
    def validate_selling_price(cls, v: Decimal, info) -> Decimal:
        """Ensure selling price does not exceed MRP."""
        mrp = info.data.get("mrp")
        if mrp is not None and v > mrp:
            raise ValueError("selling_price must not exceed mrp")
        return v

    @field_validator("expiry_date")
    @classmethod
    def validate_expiry_date(cls, v: Optional[date]) -> Optional[date]:
        """Ensure expiry date is in the future."""
        if v is not None and v <= date.today():
            raise ValueError("expiry_date must be in the future")
        return v


class ProductCreate(ProductBase):
    """Schema for creating a product."""
    vendor_id: UUID
    variants: Optional[List[ProductVariantCreate]] = None


class ProductUpdate(BaseModel):
    """Schema for updating a product."""
    name: Optional[str] = Field(None, min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    image_url: Optional[str] = Field(None, max_length=500)
    category_id: Optional[UUID] = None
    mrp: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    selling_price: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    unit: Optional[str] = Field(None, max_length=20)
    stock_quantity: Optional[int] = Field(None, ge=0)
    low_stock_threshold: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None
    barcode: Optional[str] = Field(None, max_length=50)
    expiry_date: Optional[date] = None
    variants: Optional[List[ProductVariantUpdate]] = None


class ProductInDB(ProductBase):
    """Schema for product as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    vendor_id: UUID
    created_at: datetime
    updated_at: datetime


class ProductResponse(ProductInDB):
    """Schema for product API response."""
    variants: List[ProductVariantResponse] = []
    vendor_name: Optional[str] = None
    category_name: Optional[str] = None
    distance_km: Optional[Decimal] = None
    is_available: bool = True
    is_low_stock: bool = False
    discount_percent: Optional[Decimal] = None


class ProductListResponse(BaseModel):
    """Schema for paginated product list response."""
    model_config = ConfigDict(from_attributes=True)

    items: List[ProductResponse]
    total: int
    page: int
    page_size: int
    pages: int


class ProductFilterParams(BaseModel):
    """Schema for product filter/search parameters."""
    lat: Optional[Decimal] = Field(None, ge=-90, le=90)
    lng: Optional[Decimal] = Field(None, ge=-180, le=180)
    radius_km: Decimal = Field(default=Decimal("5.00"), ge=Decimal("0.5"), le=Decimal("50.00"))
    vendor_id: Optional[UUID] = None
    category_id: Optional[UUID] = None
    query: Optional[str] = Field(None, min_length=2, max_length=100)
    min_price: Optional[Decimal] = Field(None, ge=0)
    max_price: Optional[Decimal] = Field(None, ge=0)
    in_stock: Optional[bool] = None
    is_active: Optional[bool] = True
    sort_by: str = Field(default="relevance", pattern=r"^(relevance|price_asc|price_desc|rating|distance|newest)$")
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)

    @field_validator("max_price")
    @classmethod
    def validate_price_range(cls, v: Optional[Decimal], info) -> Optional[Decimal]:
        """Ensure max_price is greater than min_price."""
        min_price = info.data.get("min_price")
        if min_price is not None and v is not None and v < min_price:
            raise ValueError("max_price must be greater than or equal to min_price")
        return v


class ProductStockUpdate(BaseModel):
    """Schema for updating product stock."""
    stock_quantity: int = Field(..., ge=0)


class ProductPriceUpdate(BaseModel):
    """Schema for updating product price."""
    selling_price: Decimal = Field(..., gt=0, decimal_places=2)

    @field_validator("selling_price")
    @classmethod
    def validate_price(cls, v: Decimal) -> Decimal:
        """Warn if price exceeds typical MRP (validation in service layer)."""
        return v


class ProductAvailabilityUpdate(BaseModel):
    """Schema for toggling product availability."""
    is_active: bool


class ProductExpiryUpdate(BaseModel):
    """Schema for updating product expiry date."""
    expiry_date: date

    @field_validator("expiry_date")
    @classmethod
    def validate_expiry(cls, v: date) -> date:
        """Ensure expiry date is in the future."""
        if v <= date.today():
            raise ValueError("expiry_date must be in the future")
        return v


class ProductBulkUploadItem(BaseModel):
    """Schema for a single product in bulk upload."""
    name: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    category_id: UUID
    mrp: Decimal = Field(..., gt=0, decimal_places=2)
    selling_price: Decimal = Field(..., gt=0, decimal_places=2)
    unit: str = Field(..., max_length=20)
    stock_quantity: int = Field(default=0, ge=0)
    barcode: Optional[str] = Field(None, max_length=50)


class ProductBulkUploadRequest(BaseModel):
    """Schema for bulk product upload request."""
    products: List[ProductBulkUploadItem] = Field(..., min_length=1, max_length=500)


class ProductBulkUploadResponse(BaseModel):
    """Schema for bulk product upload response."""
    total: int
    created: int
    errors: List[dict] = []
    error_report_url: Optional[str] = None


class ProductCompareItem(BaseModel):
    """Schema for product comparison item."""
    product_id: UUID
    name: str
    vendor_id: UUID
    vendor_name: str
    vendor_rating: Decimal
    distance_km: Decimal
    selling_price: Decimal
    mrp: Decimal
    discount_percent: Decimal
    in_stock: bool


class ProductCompareResponse(BaseModel):
    """Schema for product comparison response."""
    query: str
    results: List[ProductCompareItem]
