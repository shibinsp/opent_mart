"""
Review API endpoints for Opent hyperlocal marketplace.

Provides endpoints for:
- Creating reviews for completed orders
- Retrieving vendor and customer reviews
- Updating and deleting reviews
- Rating summaries
- Review reporting and helpfulness voting
"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db_session, get_optional_user
from app.models.user import User
from app.models.review import Review
from app.schemas.review import (
    ReviewCreate,
    ReviewUpdate,
    ReviewResponse,
    ReviewListResponse,
    ReviewStats,
    VendorRatingSummary,
    ReviewFilterParams,
)
from app.services.review import ReviewService, ReviewError

router = APIRouter()


def _review_to_response(review: Review, is_editable: bool = False) -> ReviewResponse:
    """Convert Review model to ReviewResponse schema."""
    return ReviewResponse(
        id=review.id,
        order_id=review.order_id,
        customer_id=review.customer_id,
        vendor_id=review.vendor_id,
        rating=review.rating,
        delivery_rating=review.delivery_rating,
        review_text=review.review_text,
        created_at=review.created_at,
        updated_at=None,  # Review model doesn't have updated_at
        customer_name=review.customer.full_name if review.customer else None,
        customer_avatar_url=review.customer.avatar_url if review.customer else None,
        order_number=review.order.order_number if review.order else None,
        is_editable=is_editable,
    )


@router.post(
    "/orders/{order_id}/review",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a review for an order",
    description="Create a review for a completed order. One review per order allowed.",
)
async def create_review(
    order_id: UUID,
    review_data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Create a review for a completed order.
    
    - **order_id**: UUID of the delivered order
    - **rating**: Rating from 1-5 (required)
    - **review_text**: Optional written review (max 500 chars)
    - **delivery_rating**: Optional delivery experience rating (1-5)
    
    Only delivered orders can be reviewed. Each order can have only one review.
    """
    review_service = ReviewService(db)
    
    try:
        review = await review_service.create_review(
            customer_id=current_user.id,
            order_id=order_id,
            rating=review_data.rating,
            review_text=review_data.review_text,
            delivery_rating=review_data.delivery_rating,
        )
        
        # Refresh to load relationships
        await db.refresh(review, ["customer", "order"])
        
        return _review_to_response(review, is_editable=True)
        
    except ReviewError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )


@router.get(
    "/vendors/{vendor_id}/reviews",
    response_model=ReviewListResponse,
    summary="Get vendor reviews",
    description="Get paginated reviews for a vendor with optional filtering.",
)
async def get_vendor_reviews(
    vendor_id: UUID,
    min_rating: Optional[int] = Query(None, ge=1, le=5, description="Minimum rating filter"),
    max_rating: Optional[int] = Query(None, ge=1, le=5, description="Maximum rating filter"),
    has_text: Optional[bool] = Query(None, description="Filter reviews with/without text"),
    sort_by: str = Query("newest", pattern=r"^(newest|oldest|highest_rating|lowest_rating)$"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get reviews for a vendor.
    
    - **min_rating**: Filter by minimum rating (1-5)
    - **max_rating**: Filter by maximum rating (1-5)
    - **has_text**: Filter reviews with/without written text
    - **sort_by**: Sort order (newest, oldest, highest_rating, lowest_rating)
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    """
    review_service = ReviewService(db)
    
    filters = ReviewFilterParams(
        min_rating=min_rating,
        max_rating=max_rating,
        has_text=has_text,
        sort_by=sort_by,
        page=page,
        page_size=page_size,
    )
    
    reviews, total = await review_service.get_vendor_reviews(vendor_id, filters)
    
    # Calculate pages
    pages = (total + page_size - 1) // page_size
    
    # Convert to response
    review_responses = []
    for review in reviews:
        is_editable = False
        if current_user and review.customer_id == current_user.id:
            # Check if within editable window
            from datetime import datetime, timedelta
            editable_until = review.created_at + timedelta(days=7)
            is_editable = datetime.utcnow() <= editable_until
        
        review_responses.append(_review_to_response(review, is_editable))
    
    return ReviewListResponse(
        items=review_responses,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get(
    "/reviews/{review_id}",
    response_model=ReviewResponse,
    summary="Get review by ID",
    description="Get a specific review by its ID.",
)
async def get_review_by_id(
    review_id: UUID,
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get a review by ID.
    
    - **review_id**: UUID of the review
    """
    review_service = ReviewService(db)
    
    review = await review_service.get_review_by_id(review_id, include_customer=True)
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found",
        )
    
    # Check if editable for current user
    is_editable = False
    if current_user and review.customer_id == current_user.id:
        from datetime import datetime, timedelta
        editable_until = review.created_at + timedelta(days=7)
        is_editable = datetime.utcnow() <= editable_until
    
    return _review_to_response(review, is_editable)


@router.put(
    "/reviews/{review_id}",
    response_model=ReviewResponse,
    summary="Update a review",
    description="Update a review within the editable time window (7 days).",
)
async def update_review(
    review_id: UUID,
    update_data: ReviewUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update a review.
    
    Reviews can only be updated within 7 days of creation.
    
    - **rating**: New rating (1-5)
    - **review_text**: Updated review text
    - **delivery_rating**: Updated delivery rating (1-5)
    """
    review_service = ReviewService(db)
    
    try:
        review = await review_service.update_review(
            review_id=review_id,
            update_data=update_data,
            customer_id=current_user.id,
        )
        
        # Refresh to load relationships
        await db.refresh(review, ["customer", "order"])
        
        return _review_to_response(review, is_editable=True)
        
    except ReviewError as e:
        if e.code == "REVIEW_NOT_FOUND":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=e.message,
            )
        elif e.code == "UNAUTHORIZED":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=e.message,
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"code": e.code, "message": e.message},
            )


@router.delete(
    "/reviews/{review_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a review",
    description="Delete a review. Only the review author can delete.",
)
async def delete_review(
    review_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Delete a review.
    
    - **review_id**: UUID of the review to delete
    
    Only the customer who created the review can delete it.
    """
    review_service = ReviewService(db)
    
    try:
        await review_service.delete_review(
            review_id=review_id,
            customer_id=current_user.id,
        )
        
    except ReviewError as e:
        if e.code == "REVIEW_NOT_FOUND":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=e.message,
            )
        elif e.code == "UNAUTHORIZED":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=e.message,
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=e.message,
            )


@router.get(
    "/vendors/{vendor_id}/rating",
    response_model=ReviewStats,
    summary="Get vendor rating summary",
    description="Get rating statistics and breakdown for a vendor.",
)
async def get_vendor_rating_summary(
    vendor_id: UUID,
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get rating summary for a vendor.
    
    Returns:
    - Average rating
    - Total review count
    - Rating breakdown (1-5 stars)
    - Percentage distribution
    """
    review_service = ReviewService(db)
    
    summary = await review_service.get_vendor_rating_summary(vendor_id)
    
    return ReviewStats(**summary)


@router.post(
    "/reviews/{review_id}/helpful",
    status_code=status.HTTP_200_OK,
    summary="Mark review as helpful",
    description="Mark a review as helpful or not helpful.",
)
async def mark_review_helpful(
    review_id: UUID,
    is_helpful: bool = Query(True, description="Whether the review was helpful"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Mark a review as helpful or not helpful.
    
    - **is_helpful**: true to mark as helpful, false for not helpful (default: true)
    
    Users cannot vote on their own reviews.
    """
    review_service = ReviewService(db)
    
    try:
        await review_service.mark_review_helpful(
            review_id=review_id,
            user_id=current_user.id,
            is_helpful=is_helpful,
        )
        
        return {
            "success": True,
            "message": "Vote recorded successfully",
            "review_id": str(review_id),
            "is_helpful": is_helpful,
        }
        
    except ReviewError as e:
        if e.code == "REVIEW_NOT_FOUND":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=e.message,
            )
        elif e.code == "SELF_VOTE":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=e.message,
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=e.message,
            )


@router.post(
    "/reviews/{review_id}/report",
    status_code=status.HTTP_200_OK,
    summary="Report a review",
    description="Report a review for moderation.",
)
async def report_review(
    review_id: UUID,
    reason: str = Query(..., min_length=5, max_length=500, description="Reason for reporting"),
    report_type: str = Query(
        "inappropriate",
        pattern=r"^(inappropriate|fake|spam|offensive|other)$",
        description="Type of report"
    ),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Report a review for moderation.
    
    - **reason**: Detailed reason for reporting (5-500 chars)
    - **report_type**: Type of issue (inappropriate, fake, spam, offensive, other)
    
    Users cannot report their own reviews.
    """
    review_service = ReviewService(db)
    
    try:
        await review_service.report_review(
            review_id=review_id,
            reason=f"[{report_type}] {reason}",
            user_id=current_user.id,
        )
        
        return {
            "success": True,
            "message": "Review reported successfully",
            "review_id": str(review_id),
        }
        
    except ReviewError as e:
        if e.code == "REVIEW_NOT_FOUND":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=e.message,
            )
        elif e.code == "SELF_REPORT":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=e.message,
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=e.message,
            )


@router.get(
    "/users/me/reviews",
    response_model=ReviewListResponse,
    summary="Get my reviews",
    description="Get reviews written by the current user.",
)
async def get_my_reviews(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get reviews written by the current user.
    
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    """
    review_service = ReviewService(db)
    
    reviews, total = await review_service.get_customer_reviews(
        customer_id=current_user.id,
        page=page,
        page_size=page_size,
    )
    
    # Calculate pages
    pages = (total + page_size - 1) // page_size
    
    # Convert to response
    review_responses = []
    for review in reviews:
        # Check if editable
        from datetime import datetime, timedelta
        editable_until = review.created_at + timedelta(days=7)
        is_editable = datetime.utcnow() <= editable_until
        
        review_responses.append(_review_to_response(review, is_editable))
    
    return ReviewListResponse(
        items=review_responses,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get(
    "/users/me/reviewable-orders",
    summary="Get reviewable orders",
    description="Get orders that can be reviewed by the current user.",
)
async def get_reviewable_orders(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get delivered orders that haven't been reviewed yet.
    
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    """
    review_service = ReviewService(db)
    
    orders, total = await review_service.get_reviewable_orders(
        customer_id=current_user.id,
        page=page,
        page_size=page_size,
    )
    
    # Calculate pages
    pages = (total + page_size - 1) // page_size
    
    # Convert to response
    order_list = []
    for order in orders:
        order_list.append({
            "id": str(order.id),
            "order_number": order.order_number,
            "vendor_name": order.vendor.business_name if order.vendor else None,
            "delivered_at": order.delivered_at.isoformat() if order.delivered_at else None,
            "total": str(order.total),
        })
    
    return {
        "items": order_list,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": pages,
    }


@router.get(
    "/orders/{order_id}/can-review",
    summary="Check if order can be reviewed",
    description="Check if the current user can review a specific order.",
)
async def can_review_order(
    order_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Check if an order can be reviewed.
    
    Returns:
    - can_review: Boolean indicating if review is possible
    - reason: Explanation if review is not possible
    """
    review_service = ReviewService(db)
    
    can_review, reason = await review_service.can_review_order(
        customer_id=current_user.id,
        order_id=order_id,
    )
    
    return {
        "can_review": can_review,
        "reason": reason,
        "order_id": str(order_id),
    }
