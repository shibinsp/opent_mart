"""
Review service for Opent hyperlocal marketplace.

Handles review operations including:
- Creating reviews for completed orders
- Retrieving vendor and customer reviews
- Updating and deleting reviews
- Calculating rating summaries
- Review reporting and helpfulness voting
"""

import uuid
from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy import select, and_, desc, asc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.review import Review
from app.models.order import Order, OrderStatus
from app.models.vendor import Vendor
from app.models.user import User
from app.schemas.review import ReviewCreate, ReviewUpdate, ReviewFilterParams


class ReviewError(Exception):
    """Custom exception for review operations."""
    
    def __init__(self, message: str, code: str = "REVIEW_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class ReviewService:
    """Service for review operations."""
    
    # Review editable window in days
    EDITABLE_WINDOW_DAYS = 7
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_review(
        self,
        customer_id: uuid.UUID,
        order_id: uuid.UUID,
        rating: int,
        review_text: Optional[str] = None,
        delivery_rating: Optional[int] = None,
    ) -> Review:
        """
        Create a new review for a completed order.
        
        Args:
            customer_id: Customer user ID
            order_id: Order ID being reviewed
            rating: Rating from 1-5
            review_text: Optional written review
            delivery_rating: Optional delivery experience rating (1-5)
            
        Returns:
            Created Review object
            
        Raises:
            ReviewError: If validation fails or order not eligible
        """
        # Get the order
        result = await self.db.execute(
            select(Order).where(Order.id == order_id)
        )
        order = result.scalar_one_or_none()
        
        if not order:
            raise ReviewError("Order not found", "ORDER_NOT_FOUND")
        
        # Verify order belongs to customer
        if order.customer_id != customer_id:
            raise ReviewError("Not authorized to review this order", "UNAUTHORIZED")
        
        # Check order status - only delivered orders can be reviewed
        if order.status != OrderStatus.DELIVERED:
            raise ReviewError(
                f"Cannot review order in {order.status.value} status. "
                "Order must be delivered.",
                "INVALID_ORDER_STATUS"
            )
        
        # Check if review already exists
        result = await self.db.execute(
            select(Review).where(Review.order_id == order_id)
        )
        existing_review = result.scalar_one_or_none()
        
        if existing_review:
            raise ReviewError("Review already exists for this order", "REVIEW_EXISTS")
        
        # Validate rating
        if not 1 <= rating <= 5:
            raise ReviewError("Rating must be between 1 and 5", "INVALID_RATING")
        
        # Validate delivery rating if provided
        if delivery_rating is not None and not 1 <= delivery_rating <= 5:
            raise ReviewError("Delivery rating must be between 1 and 5", "INVALID_DELIVERY_RATING")
        
        # Create review
        review = Review(
            order_id=order_id,
            customer_id=customer_id,
            vendor_id=order.vendor_id,
            rating=rating,
            review_text=review_text,
            delivery_rating=delivery_rating,
        )
        
        self.db.add(review)
        await self.db.flush()
        
        # Update vendor rating
        await self._update_vendor_rating(order.vendor_id)
        
        await self.db.flush()
        
        return review
    
    async def get_review_by_id(
        self,
        review_id: uuid.UUID,
        include_customer: bool = False,
    ) -> Optional[Review]:
        """
        Get a review by ID.
        
        Args:
            review_id: Review ID
            include_customer: Whether to load customer relationship
            
        Returns:
            Review object or None
        """
        query = select(Review).where(Review.id == review_id)
        
        if include_customer:
            query = query.options(selectinload(Review.customer))
        
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def get_vendor_reviews(
        self,
        vendor_id: uuid.UUID,
        filters: Optional[ReviewFilterParams] = None,
    ) -> Tuple[List[Review], int]:
        """
        Get reviews for a vendor with optional filtering.
        
        Args:
            vendor_id: Vendor ID
            filters: Optional filter parameters
            
        Returns:
            Tuple of (reviews list, total count)
        """
        query = select(Review).where(Review.vendor_id == vendor_id)
        
        # Apply filters
        if filters:
            if filters.min_rating:
                query = query.where(Review.rating >= filters.min_rating)
            if filters.max_rating:
                query = query.where(Review.rating <= filters.max_rating)
            if filters.has_text is not None:
                if filters.has_text:
                    query = query.where(Review.review_text.isnot(None))
                else:
                    query = query.where(Review.review_text.is_(None))
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply sorting
        sort_by = filters.sort_by if filters else "newest"
        if sort_by == "newest":
            query = query.order_by(desc(Review.created_at))
        elif sort_by == "oldest":
            query = query.order_by(asc(Review.created_at))
        elif sort_by == "highest_rating":
            query = query.order_by(desc(Review.rating))
        elif sort_by == "lowest_rating":
            query = query.order_by(asc(Review.rating))
        
        # Apply pagination
        page = filters.page if filters else 1
        page_size = filters.page_size if filters else 20
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        # Load relationships
        query = query.options(
            selectinload(Review.customer),
            selectinload(Review.order),
        )
        
        result = await self.db.execute(query)
        reviews = result.scalars().all()
        
        return list(reviews), total
    
    async def get_customer_reviews(
        self,
        customer_id: uuid.UUID,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Review], int]:
        """
        Get reviews written by a customer.
        
        Args:
            customer_id: Customer user ID
            page: Page number
            page_size: Items per page
            
        Returns:
            Tuple of (reviews list, total count)
        """
        query = select(Review).where(Review.customer_id == customer_id)
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        query = query.order_by(desc(Review.created_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        # Load relationships
        query = query.options(
            selectinload(Review.vendor),
            selectinload(Review.order),
        )
        
        result = await self.db.execute(query)
        reviews = result.scalars().all()
        
        return list(reviews), total
    
    async def update_review(
        self,
        review_id: uuid.UUID,
        update_data: ReviewUpdate,
        customer_id: uuid.UUID,
    ) -> Review:
        """
        Update a review within the editable time window.
        
        Args:
            review_id: Review ID
            update_data: Update data
            customer_id: Customer ID (for authorization)
            
        Returns:
            Updated Review object
            
        Raises:
            ReviewError: If review not found, not authorized, or not editable
        """
        review = await self.get_review_by_id(review_id)
        
        if not review:
            raise ReviewError("Review not found", "REVIEW_NOT_FOUND")
        
        # Verify ownership
        if review.customer_id != customer_id:
            raise ReviewError("Not authorized to update this review", "UNAUTHORIZED")
        
        # Check editable window
        editable_until = review.created_at + timedelta(days=self.EDITABLE_WINDOW_DAYS)
        if datetime.utcnow() > editable_until:
            raise ReviewError(
                f"Review can only be edited within {self.EDITABLE_WINDOW_DAYS} days",
                "EDIT_WINDOW_EXPIRED"
            )
        
        # Update fields
        if update_data.rating is not None:
            if not 1 <= update_data.rating <= 5:
                raise ReviewError("Rating must be between 1 and 5", "INVALID_RATING")
            review.rating = update_data.rating
        
        if update_data.review_text is not None:
            review.review_text = update_data.review_text
        
        if update_data.delivery_rating is not None:
            if not 1 <= update_data.delivery_rating <= 5:
                raise ReviewError(
                    "Delivery rating must be between 1 and 5", 
                    "INVALID_DELIVERY_RATING"
                )
            review.delivery_rating = update_data.delivery_rating
        
        await self.db.flush()
        
        # Update vendor rating
        await self._update_vendor_rating(review.vendor_id)
        
        await self.db.flush()
        
        return review
    
    async def delete_review(
        self,
        review_id: uuid.UUID,
        customer_id: uuid.UUID,
    ) -> bool:
        """
        Delete a review.
        
        Args:
            review_id: Review ID
            customer_id: Customer ID (for authorization)
            
        Returns:
            True if deleted successfully
            
        Raises:
            ReviewError: If review not found or not authorized
        """
        review = await self.get_review_by_id(review_id)
        
        if not review:
            raise ReviewError("Review not found", "REVIEW_NOT_FOUND")
        
        # Verify ownership
        if review.customer_id != customer_id:
            raise ReviewError("Not authorized to delete this review", "UNAUTHORIZED")
        
        vendor_id = review.vendor_id
        
        await self.db.delete(review)
        await self.db.flush()
        
        # Update vendor rating
        await self._update_vendor_rating(vendor_id)
        
        await self.db.flush()
        
        return True
    
    async def get_vendor_rating_summary(
        self,
        vendor_id: uuid.UUID,
    ) -> Dict[str, Any]:
        """
        Get rating summary for a vendor.
        
        Args:
            vendor_id: Vendor ID
            
        Returns:
            Dictionary with rating statistics
        """
        # Get all ratings for vendor
        result = await self.db.execute(
            select(Review.rating).where(Review.vendor_id == vendor_id)
        )
        ratings = [r[0] for r in result.all()]
        
        if not ratings:
            return {
                "vendor_id": str(vendor_id),
                "avg_rating": 0.0,
                "total_reviews": 0,
                "rating_breakdown": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
                "five_star_percent": 0.0,
                "four_star_percent": 0.0,
                "three_star_percent": 0.0,
                "two_star_percent": 0.0,
                "one_star_percent": 0.0,
            }
        
        total = len(ratings)
        avg_rating = sum(ratings) / total
        
        # Calculate breakdown
        breakdown = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        for rating in ratings:
            breakdown[rating] = breakdown.get(rating, 0) + 1
        
        return {
            "vendor_id": str(vendor_id),
            "avg_rating": round(avg_rating, 2),
            "total_reviews": total,
            "rating_breakdown": breakdown,
            "five_star_percent": round(breakdown[5] / total * 100, 1),
            "four_star_percent": round(breakdown[4] / total * 100, 1),
            "three_star_percent": round(breakdown[3] / total * 100, 1),
            "two_star_percent": round(breakdown[2] / total * 100, 1),
            "one_star_percent": round(breakdown[1] / total * 100, 1),
        }
    
    async def report_review(
        self,
        review_id: uuid.UUID,
        reason: str,
        user_id: uuid.UUID,
    ) -> bool:
        """
        Report a review for moderation.
        
        Args:
            review_id: Review ID
            reason: Report reason
            user_id: User ID reporting the review
            
        Returns:
            True if report was recorded
            
        Raises:
            ReviewError: If review not found or user already reported
        """
        review = await self.get_review_by_id(review_id)
        
        if not review:
            raise ReviewError("Review not found", "REVIEW_NOT_FOUND")
        
        # Prevent self-reporting
        if review.customer_id == user_id:
            raise ReviewError("Cannot report your own review", "SELF_REPORT")
        
        # TODO: Implement review report storage
        # This would typically create a record in a review_reports table
        
        return True
    
    async def mark_review_helpful(
        self,
        review_id: uuid.UUID,
        user_id: uuid.UUID,
        is_helpful: bool = True,
    ) -> bool:
        """
        Mark a review as helpful or not helpful.
        
        Args:
            review_id: Review ID
            user_id: User ID marking the review
            is_helpful: Whether the review was helpful
            
        Returns:
            True if vote was recorded
            
        Raises:
            ReviewError: If review not found or user already voted
        """
        review = await self.get_review_by_id(review_id)
        
        if not review:
            raise ReviewError("Review not found", "REVIEW_NOT_FOUND")
        
        # Prevent self-voting
        if review.customer_id == user_id:
            raise ReviewError("Cannot vote on your own review", "SELF_VOTE")
        
        # TODO: Implement helpful vote storage
        # This would typically create/update a record in a review_votes table
        
        return True
    
    async def can_review_order(
        self,
        customer_id: uuid.UUID,
        order_id: uuid.UUID,
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if a customer can review an order.
        
        Args:
            customer_id: Customer user ID
            order_id: Order ID
            
        Returns:
            Tuple of (can_review, reason)
        """
        result = await self.db.execute(
            select(Order).where(Order.id == order_id)
        )
        order = result.scalar_one_or_none()
        
        if not order:
            return False, "Order not found"
        
        if order.customer_id != customer_id:
            return False, "Not authorized"
        
        if order.status != OrderStatus.DELIVERED:
            return False, f"Order must be delivered to review (current: {order.status.value})"
        
        # Check if already reviewed
        result = await self.db.execute(
            select(Review).where(Review.order_id == order_id)
        )
        if result.scalar_one_or_none():
            return False, "Order already reviewed"
        
        return True, None
    
    async def _update_vendor_rating(self, vendor_id: uuid.UUID) -> None:
        """
        Recalculate and update vendor's average rating.
        
        Args:
            vendor_id: Vendor ID
        """
        result = await self.db.execute(
            select(
                func.avg(Review.rating).label("avg_rating"),
                func.count(Review.id).label("total_reviews")
            ).where(Review.vendor_id == vendor_id)
        )
        row = result.one_or_none()
        
        if row:
            avg_rating = row.avg_rating or Decimal("0.00")
            total_reviews = row.total_reviews or 0
            
            # Update vendor
            result = await self.db.execute(
                select(Vendor).where(Vendor.id == vendor_id)
            )
            vendor = result.scalar_one_or_none()
            
            if vendor:
                vendor.avg_rating = Decimal(str(round(avg_rating, 2)))
                vendor.total_reviews = total_reviews
    
    async def get_reviewable_orders(
        self,
        customer_id: uuid.UUID,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Order], int]:
        """
        Get orders that can be reviewed by the customer.
        
        Args:
            customer_id: Customer user ID
            page: Page number
            page_size: Items per page
            
        Returns:
            Tuple of (orders list, total count)
        """
        # Get orders that are delivered and not yet reviewed
        subquery = select(Review.order_id).where(
            Review.customer_id == customer_id
        ).subquery()
        
        query = select(Order).where(
            and_(
                Order.customer_id == customer_id,
                Order.status == OrderStatus.DELIVERED,
                Order.id.notin_(subquery)
            )
        )
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        query = query.order_by(desc(Order.delivered_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        # Load relationships
        query = query.options(
            selectinload(Order.vendor),
            selectinload(Order.items),
        )
        
        result = await self.db.execute(query)
        orders = result.scalars().all()
        
        return list(orders), total
