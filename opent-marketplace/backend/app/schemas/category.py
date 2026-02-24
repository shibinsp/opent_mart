"""
Category schemas for Opent hyperlocal marketplace.
"""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CategoryBase(BaseModel):
    """Base schema with common category fields."""
    name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    icon_url: Optional[str] = Field(None, max_length=500)
    image_url: Optional[str] = Field(None, max_length=500)
    parent_id: Optional[UUID] = None
    sort_order: int = Field(default=0, ge=0)
    is_active: bool = True


class CategoryCreate(CategoryBase):
    """Schema for creating a category."""
    pass


class CategoryUpdate(BaseModel):
    """Schema for updating a category."""
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    icon_url: Optional[str] = Field(None, max_length=500)
    image_url: Optional[str] = Field(None, max_length=500)
    parent_id: Optional[UUID] = None
    sort_order: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None


class CategoryInDB(CategoryBase):
    """Schema for category as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime


class CategoryResponse(CategoryInDB):
    """Schema for category API response."""
    children: Optional[List["CategoryResponse"]] = None
    product_count: Optional[int] = None
    full_path: Optional[str] = None


class CategoryListResponse(BaseModel):
    """Schema for paginated category list response."""
    model_config = ConfigDict(from_attributes=True)

    items: List[CategoryResponse]
    total: int
    page: int
    page_size: int
    pages: int


class CategoryTreeResponse(BaseModel):
    """Schema for hierarchical category tree response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: Optional[str] = None
    icon_url: Optional[str] = None
    image_url: Optional[str] = None
    sort_order: int
    is_active: bool
    children: List["CategoryTreeResponse"] = []
    product_count: int = 0


class CategoryWithVendorCount(BaseModel):
    """Schema for category with vendor count."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    icon_url: Optional[str] = None
    vendor_count: int
    product_count: int


class VendorCategoryLink(BaseModel):
    """Schema for linking vendor to categories."""
    category_ids: List[UUID] = Field(..., min_length=1)


class VendorCategoryResponse(BaseModel):
    """Schema for vendor's categories response."""
    model_config = ConfigDict(from_attributes=True)

    vendor_id: UUID
    categories: List[CategoryResponse]
