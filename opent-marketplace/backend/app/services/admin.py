"""
Admin service for Opent hyperlocal marketplace.

Handles admin operations including:
- Dashboard statistics
- Vendor management (approve, reject, suspend)
- User management
- Order management
- Dispute resolution
- Financial reports
- Platform settings
"""

import uuid
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional, List, Dict, Any, Tuple
from enum import Enum

from sqlalchemy import select, and_, or_, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.user import User, UserRole
from app.models.vendor import Vendor, VendorStatus, KYCStatus
from app.models.order import Order, OrderStatus, PaymentStatus
from app.models.audit_log import AuditLog
from app.models.kyc_document import KYCDocument
from app.services.audit import AuditService
from app.core.config import settings


class AdminError(Exception):
    """Custom exception for admin operations."""
    
    def __init__(self, message: str, code: str = "ADMIN_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class AdminService:
    """Service for admin operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.audit_service = AuditService(db)
    
    async def get_dashboard_stats(self) -> Dict[str, Any]:
        """
        Get platform dashboard statistics.
        
        Returns:
            Dictionary containing platform statistics
        """
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        thirty_days_ago = today - timedelta(days=30)
        
        # User statistics
        total_users_result = await self.db.execute(select(func.count()).where(User.role == UserRole.CUSTOMER))
        total_users = total_users_result.scalar()
        
        new_users_today_result = await self.db.execute(
            select(func.count()).where(
                and_(
                    User.role == UserRole.CUSTOMER,
                    User.created_at >= today,
                )
            )
        )
        new_users_today = new_users_today_result.scalar()
        
        # Vendor statistics
        total_vendors_result = await self.db.execute(select(func.count()).where(Vendor.status == VendorStatus.APPROVED))
        total_vendors = total_vendors_result.scalar()
        
        pending_vendors_result = await self.db.execute(
            select(func.count()).where(
                and_(
                    Vendor.status == VendorStatus.PENDING,
                    Vendor.kyc_status == KYCStatus.SUBMITTED,
                )
            )
        )
        pending_vendors = pending_vendors_result.scalar()
        
        # Order statistics
        total_orders_result = await self.db.execute(select(func.count()).select_from(Order))
        total_orders = total_orders_result.scalar()
        
        orders_today_result = await self.db.execute(
            select(func.count()).where(Order.placed_at >= today)
        )
        orders_today = orders_today_result.scalar()
        
        # Revenue statistics
        revenue_result = await self.db.execute(
            select(func.sum(Order.total)).where(
                and_(
                    Order.status == OrderStatus.DELIVERED,
                    Order.payment_status == PaymentStatus.CAPTURED,
                )
            )
        )
        total_revenue = revenue_result.scalar() or Decimal("0.00")
        
        revenue_today_result = await self.db.execute(
            select(func.sum(Order.total)).where(
                and_(
                    Order.status == OrderStatus.DELIVERED,
                    Order.payment_status == PaymentStatus.CAPTURED,
                    Order.delivered_at >= today,
                )
            )
        )
        revenue_today = revenue_today_result.scalar() or Decimal("0.00")
        
        # Order status breakdown
        status_breakdown = {}
        for status in OrderStatus:
            count_result = await self.db.execute(
                select(func.count()).where(Order.status == status)
            )
            status_breakdown[status.value] = count_result.scalar()
        
        # Recent activity (last 30 days)
        recent_orders_result = await self.db.execute(
            select(func.count()).where(Order.placed_at >= thirty_days_ago)
        )
        recent_orders = recent_orders_result.scalar()
        
        recent_revenue_result = await self.db.execute(
            select(func.sum(Order.total)).where(
                and_(
                    Order.status == OrderStatus.DELIVERED,
                    Order.payment_status == PaymentStatus.CAPTURED,
                    Order.delivered_at >= thirty_days_ago,
                )
            )
        )
        recent_revenue = recent_revenue_result.scalar() or Decimal("0.00")
        
        return {
            "users": {
                "total": total_users,
                "new_today": new_users_today,
            },
            "vendors": {
                "total": total_vendors,
                "pending_approval": pending_vendors,
            },
            "orders": {
                "total": total_orders,
                "today": orders_today,
                "last_30_days": recent_orders,
                "by_status": status_breakdown,
            },
            "revenue": {
                "total": total_revenue,
                "today": revenue_today,
                "last_30_days": recent_revenue,
            },
            "timestamp": datetime.utcnow(),
        }
    
    async def get_pending_vendors(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> Dict[str, Any]:
        """
        Get list of vendors pending KYC approval.
        
        Args:
            page: Page number
            page_size: Items per page
            
        Returns:
            Dictionary containing pending vendors and metadata
        """
        query = select(Vendor).where(
            and_(
                Vendor.status == VendorStatus.PENDING,
                Vendor.kyc_status.in_([KYCStatus.SUBMITTED, KYCStatus.PENDING]),
            )
        ).options(
            selectinload(Vendor.user),
            selectinload(Vendor.kyc_documents),
        )
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        query = query.order_by(desc(Vendor.created_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await self.db.execute(query)
        vendors = result.scalars().all()
        
        return {
            "items": list(vendors),
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size,
        }
    
    async def approve_vendor(
        self,
        vendor_id: uuid.UUID,
        admin_id: uuid.UUID,
    ) -> Vendor:
        """
        Approve a vendor.
        
        Args:
            vendor_id: Vendor UUID
            admin_id: Admin user UUID
            
        Returns:
            Updated Vendor object
        """
        result = await self.db.execute(
            select(Vendor).where(Vendor.id == vendor_id)
        )
        vendor = result.scalar_one_or_none()
        
        if not vendor:
            raise AdminError("Vendor not found", "VENDOR_NOT_FOUND")
        
        if vendor.status == VendorStatus.APPROVED:
            raise AdminError("Vendor is already approved", "ALREADY_APPROVED")
        
        # Store old value for audit
        old_value = {
            "status": vendor.status.value,
            "kyc_status": vendor.kyc_status.value,
        }
        
        # Update vendor
        vendor.status = VendorStatus.APPROVED
        vendor.kyc_status = KYCStatus.VERIFIED
        await self.db.flush()
        
        # Log audit
        await self.audit_service.log_action(
            user_id=admin_id,
            entity_type="vendor",
            entity_id=vendor_id,
            action="approve",
            old_value=old_value,
            new_value={
                "status": vendor.status.value,
                "kyc_status": vendor.kyc_status.value,
            },
        )
        
        return vendor
    
    async def reject_vendor(
        self,
        vendor_id: uuid.UUID,
        reason: str,
        admin_id: uuid.UUID,
    ) -> Vendor:
        """
        Reject a vendor.
        
        Args:
            vendor_id: Vendor UUID
            reason: Rejection reason
            admin_id: Admin user UUID
            
        Returns:
            Updated Vendor object
        """
        result = await self.db.execute(
            select(Vendor).where(Vendor.id == vendor_id)
        )
        vendor = result.scalar_one_or_none()
        
        if not vendor:
            raise AdminError("Vendor not found", "VENDOR_NOT_FOUND")
        
        if vendor.status == VendorStatus.REJECTED:
            raise AdminError("Vendor is already rejected", "ALREADY_REJECTED")
        
        # Store old value for audit
        old_value = {
            "status": vendor.status.value,
            "kyc_status": vendor.kyc_status.value,
        }
        
        # Update vendor
        vendor.status = VendorStatus.REJECTED
        vendor.kyc_status = KYCStatus.REJECTED
        await self.db.flush()
        
        # Log audit
        await self.audit_service.log_action(
            user_id=admin_id,
            entity_type="vendor",
            entity_id=vendor_id,
            action="reject",
            old_value=old_value,
            new_value={
                "status": vendor.status.value,
                "kyc_status": vendor.kyc_status.value,
                "rejection_reason": reason,
            },
        )
        
        return vendor
    
    async def suspend_vendor(
        self,
        vendor_id: uuid.UUID,
        reason: str,
        admin_id: uuid.UUID,
    ) -> Vendor:
        """
        Suspend a vendor.
        
        Args:
            vendor_id: Vendor UUID
            reason: Suspension reason
            admin_id: Admin user UUID
            
        Returns:
            Updated Vendor object
        """
        result = await self.db.execute(
            select(Vendor).where(Vendor.id == vendor_id)
        )
        vendor = result.scalar_one_or_none()
        
        if not vendor:
            raise AdminError("Vendor not found", "VENDOR_NOT_FOUND")
        
        if vendor.status == VendorStatus.SUSPENDED:
            raise AdminError("Vendor is already suspended", "ALREADY_SUSPENDED")
        
        # Store old value for audit
        old_value = {
            "status": vendor.status.value,
        }
        
        # Update vendor
        vendor.status = VendorStatus.SUSPENDED
        await self.db.flush()
        
        # Log audit
        await self.audit_service.log_action(
            user_id=admin_id,
            entity_type="vendor",
            entity_id=vendor_id,
            action="suspend",
            old_value=old_value,
            new_value={
                "status": vendor.status.value,
                "suspension_reason": reason,
            },
        )
        
        return vendor
    
    async def get_all_users(
        self,
        filters: Optional[Dict[str, Any]] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Dict[str, Any]:
        """
        Get list of all users.
        
        Args:
            filters: Optional filter parameters
            page: Page number
            page_size: Items per page
            
        Returns:
            Dictionary containing users and metadata
        """
        query = select(User)
        
        # Apply filters
        if filters:
            if filters.get("role"):
                query = query.where(User.role == UserRole(filters["role"]))
            if filters.get("is_active") is not None:
                query = query.where(User.is_active == filters["is_active"])
            if filters.get("is_verified") is not None:
                query = query.where(User.is_verified == filters["is_verified"])
            if filters.get("search"):
                search = f"%{filters['search']}%"
                query = query.where(
                    or_(
                        User.full_name.ilike(search),
                        User.phone.ilike(search),
                        User.email.ilike(search) if User.email else False,
                    )
                )
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        query = query.order_by(desc(User.created_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await self.db.execute(query)
        users = result.scalars().all()
        
        return {
            "items": list(users),
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size,
        }
    
    async def get_all_orders(
        self,
        filters: Optional[Dict[str, Any]] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Dict[str, Any]:
        """
        Get list of all orders.
        
        Args:
            filters: Optional filter parameters
            page: Page number
            page_size: Items per page
            
        Returns:
            Dictionary containing orders and metadata
        """
        query = select(Order).options(
            selectinload(Order.customer),
            selectinload(Order.vendor),
        )
        
        # Apply filters
        if filters:
            if filters.get("status"):
                query = query.where(Order.status == OrderStatus(filters["status"]))
            if filters.get("payment_status"):
                query = query.where(Order.payment_status == PaymentStatus(filters["payment_status"]))
            if filters.get("vendor_id"):
                query = query.where(Order.vendor_id == filters["vendor_id"])
            if filters.get("customer_id"):
                query = query.where(Order.customer_id == filters["customer_id"])
            if filters.get("from_date"):
                query = query.where(Order.placed_at >= filters["from_date"])
            if filters.get("to_date"):
                query = query.where(Order.placed_at <= filters["to_date"])
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        query = query.order_by(desc(Order.placed_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await self.db.execute(query)
        orders = result.scalars().all()
        
        return {
            "items": list(orders),
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size,
        }
    
    async def get_disputes(
        self,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Dict[str, Any]:
        """
        Get list of order disputes.
        
        Note: In a full implementation, this would use a dedicated Dispute model.
        For now, we'll return cancelled orders with reasons as disputes.
        
        Args:
            status: Filter by dispute status
            page: Page number
            page_size: Items per page
            
        Returns:
            Dictionary containing disputes and metadata
        """
        # For now, treat cancelled orders as disputes
        query = select(Order).where(
            Order.status == OrderStatus.CANCELLED
        ).options(
            selectinload(Order.customer),
            selectinload(Order.vendor),
        )
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        query = query.order_by(desc(Order.cancelled_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await self.db.execute(query)
        orders = result.scalars().all()
        
        # Transform orders into dispute format
        disputes = []
        for order in orders:
            disputes.append({
                "dispute_id": f"DSP-{order.order_number}",
                "order_id": order.id,
                "order_number": order.order_number,
                "customer_id": order.customer_id,
                "vendor_id": order.vendor_id,
                "amount": order.total,
                "reason": order.cancellation_reason,
                "status": "open" if not order.cancellation_reason else "resolved",
                "created_at": order.cancelled_at,
            })
        
        return {
            "items": disputes,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size,
        }
    
    async def resolve_dispute(
        self,
        dispute_id: str,
        resolution: str,
        admin_id: uuid.UUID,
    ) -> Dict[str, Any]:
        """
        Resolve an order dispute.
        
        Args:
            dispute_id: Dispute ID
            resolution: Resolution details
            admin_id: Admin user UUID
            
        Returns:
            Dictionary containing resolution result
        """
        # Extract order number from dispute ID (format: DSP-ORD-YYYYMMDD-XXXXX)
        order_number = dispute_id.replace("DSP-", "")
        
        result = await self.db.execute(
            select(Order).where(Order.order_number == order_number)
        )
        order = result.scalar_one_or_none()
        
        if not order:
            raise AdminError("Dispute not found", "DISPUTE_NOT_FOUND")
        
        # Update order with resolution
        order.cancellation_reason = f"[RESOLVED] {resolution}"
        await self.db.flush()
        
        # Log audit
        await self.audit_service.log_action(
            user_id=admin_id,
            entity_type="dispute",
            entity_id=order.id,
            action="resolve",
            old_value={"status": "open"},
            new_value={"status": "resolved", "resolution": resolution},
        )
        
        return {
            "dispute_id": dispute_id,
            "order_id": order.id,
            "status": "resolved",
            "resolution": resolution,
            "resolved_at": datetime.utcnow(),
            "resolved_by": admin_id,
        }
    
    async def get_financial_reports(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Get financial reports for a date range.
        
        Args:
            start_date: Start date
            end_date: End date
            
        Returns:
            Dictionary containing financial data
        """
        if not end_date:
            end_date = datetime.utcnow()
        if not start_date:
            start_date = end_date - timedelta(days=30)
        
        # Total revenue
        revenue_result = await self.db.execute(
            select(func.sum(Order.total)).where(
                and_(
                    Order.status == OrderStatus.DELIVERED,
                    Order.payment_status == PaymentStatus.CAPTURED,
                    Order.delivered_at >= start_date,
                    Order.delivered_at <= end_date,
                )
            )
        )
        total_revenue = revenue_result.scalar() or Decimal("0.00")
        
        # Total orders
        orders_result = await self.db.execute(
            select(func.count()).where(
                and_(
                    Order.placed_at >= start_date,
                    Order.placed_at <= end_date,
                )
            )
        )
        total_orders = orders_result.scalar()
        
        # Completed orders
        completed_result = await self.db.execute(
            select(func.count()).where(
                and_(
                    Order.status == OrderStatus.DELIVERED,
                    Order.delivered_at >= start_date,
                    Order.delivered_at <= end_date,
                )
            )
        )
        completed_orders = completed_result.scalar()
        
        # Cancelled orders
        cancelled_result = await self.db.execute(
            select(func.count()).where(
                and_(
                    Order.status == OrderStatus.CANCELLED,
                    Order.cancelled_at >= start_date,
                    Order.cancelled_at <= end_date,
                )
            )
        )
        cancelled_orders = cancelled_result.scalar()
        
        # Revenue by payment method
        method_revenue_result = await self.db.execute(
            select(
                Order.payment_method,
                func.sum(Order.total).label("revenue"),
                func.count().label("count"),
            ).where(
                and_(
                    Order.status == OrderStatus.DELIVERED,
                    Order.payment_status == PaymentStatus.CAPTURED,
                    Order.delivered_at >= start_date,
                    Order.delivered_at <= end_date,
                )
            ).group_by(Order.payment_method)
        )
        by_payment_method = {
            row.payment_method.value: {
                "revenue": row.revenue or Decimal("0.00"),
                "orders": row.count,
            }
            for row in method_revenue_result.all()
        }
        
        # Commission calculation (assuming 10% average commission)
        avg_commission_rate = Decimal("10.00")
        estimated_commission = total_revenue * (avg_commission_rate / 100)
        
        return {
            "period": {
                "start": start_date,
                "end": end_date,
            },
            "summary": {
                "total_revenue": total_revenue,
                "total_orders": total_orders,
                "completed_orders": completed_orders,
                "cancelled_orders": cancelled_orders,
                "completion_rate": (completed_orders / total_orders * 100) if total_orders > 0 else 0,
                "estimated_commission": estimated_commission,
            },
            "by_payment_method": by_payment_method,
        }
    
    async def update_platform_settings(
        self,
        settings_data: Dict[str, Any],
        admin_id: uuid.UUID,
    ) -> Dict[str, Any]:
        """
        Update platform settings.
        
        Note: In a full implementation, this would update a Settings model.
        For now, we'll return the settings that would be updated.
        
        Args:
            settings_data: Settings to update
            admin_id: Admin user UUID
            
        Returns:
            Dictionary containing updated settings
        """
        # Log audit
        await self.audit_service.log_action(
            user_id=admin_id,
            entity_type="platform_settings",
            entity_id=uuid.UUID(int=0),  # System entity
            action="update",
            old_value={},
            new_value=settings_data,
        )
        
        return {
            "updated_settings": settings_data,
            "updated_at": datetime.utcnow(),
            "updated_by": admin_id,
        }
