"""
Review schemas for Opent hyperlocal marketplace.
"""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ReviewBase(BaseModel):
    """Base schema with common review fields."""
    rating: int = Field(..., ge=1, le=5, description="1-5 star rating")
    review_text: Optional[str] = Field(None, max_length=500, description="Written review")
    delivery_rating: Optional[int] = Field(None, ge=1, le=5, description="Delivery experience rating")

    @field_validator("review_text")
    @classmethod
    def sanitize_review_text(cls, v: Optional[str]) -> Optional[str]:
        """Basic sanitization of review text."""
        if v is None:
            return v
        # Remove excessive whitespace
        v = " ".join(v.split())
        return v.strip() if v else None


class ReviewCreate(ReviewBase):
    """Schema for creating a review."""
    order_id: UUID
    vendor_id: UUID


class ReviewUpdate(BaseModel):
    """Schema for updating a review (limited time window)."""
    rating: Optional[int] = Field(None, ge=1, le=5)
    review_text: Optional[str] = Field(None, max_length=500)
    delivery_rating: Optional[int] = Field(None, ge=1, le=5)


class ReviewInDB(ReviewBase):
    """Schema for review as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    order_id: UUID
    customer_id: UUID
    vendor_id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None


class ReviewResponse(ReviewInDB):
    """Schema for review API response."""
    customer_name: Optional[str] = None
    customer_avatar_url: Optional[str] = None
    order_number: Optional[str] = None
    is_editable: bool = False


class ReviewListResponse(BaseModel):
    """Schema for paginated review list response."""
    model_config = ConfigDict(from_attributes=True)

    items: List[ReviewResponse]
    total: int
    page: int
    page_size: int
    pages: int


class ReviewStats(BaseModel):
    """Schema for review statistics."""
    model_config = ConfigDict(from_attributes=True)

    vendor_id: UUID
    avg_rating: float
    total_reviews: int
    rating_breakdown: dict  # {1: count, 2: count, ..., 5: count}
    five_star_percent: float
    four_star_percent: float
    three_star_percent: float
    two_star_percent: float
    one_star_percent: float


class ReviewFilterParams(BaseModel):
    """Schema for review filter parameters."""
    vendor_id: Optional[UUID] = None
    customer_id: Optional[UUID] = None
    min_rating: Optional[int] = Field(None, ge=1, le=5)
    max_rating: Optional[int] = Field(None, ge=1, le=5)
    has_text: Optional[bool] = None
    sort_by: str = Field(default="newest", pattern=r"^(newest|oldest|highest_rating|lowest_rating|most_helpful)$")
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class ReviewHelpfulVote(BaseModel):
    """Schema for marking a review as helpful."""
    review_id: UUID
    is_helpful: bool = True


class ReviewReportRequest(BaseModel):
    """Schema for reporting a review."""
    review_id: UUID
    reason: str = Field(..., min_length=5, max_length=500)
    report_type: str = Field(..., pattern=r"^(inappropriate|fake|spam|offensive|other)$")


class VendorRatingSummary(BaseModel):
    """Schema for vendor rating summary (for vendor profile)."""
    model_config = ConfigDict(from_attributes=True)

    vendor_id: UUID
    avg_rating: float
    total_reviews: int
    recent_reviews: List[ReviewResponse] = []
    rating_trend: str = Field(..., pattern=r"^(improving|stable|declining|insufficient_data)$")
