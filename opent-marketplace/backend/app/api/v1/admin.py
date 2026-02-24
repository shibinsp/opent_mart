"""
Admin API endpoints for Opent hyperlocal marketplace.

Handles admin operations:
- Dashboard statistics
- Vendor management (approve, reject, suspend)
- User management
- Order management
- Dispute resolution
- Financial reports
- Audit logs
"""

import uuid
from typing import Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, get_current_user
from app.models.user import User, UserRole
from app.services.admin import AdminService, AdminError
from app.services.audit import AuditService

router = APIRouter()


async def get_current_admin_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Dependency to verify admin access.
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )
    return current_user


@router.get("/admin/dashboard")
async def get_dashboard_stats(
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get platform dashboard statistics.
    
    Returns comprehensive statistics about:
    - Users (total, new today)
    - Vendors (total, pending approval)
    - Orders (total, today, by status)
    - Revenue (total, today, last 30 days)
    """
    admin_service = AdminService(db)
    
    try:
        stats = await admin_service.get_dashboard_stats()
    except AdminError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return stats


@router.get("/admin/vendors/pending")
async def get_pending_vendors(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get list of vendors pending KYC approval.
    
    Query parameters:
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    """
    admin_service = AdminService(db)
    
    try:
        result = await admin_service.get_pending_vendors(
            page=page,
            page_size=page_size,
        )
    except AdminError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return result


@router.patch("/admin/vendors/{vendor_id}/approve")
async def approve_vendor(
    vendor_id: uuid.UUID,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Approve a vendor.
    
    - **vendor_id**: Vendor UUID to approve
    """
    admin_service = AdminService(db)
    
    try:
        vendor = await admin_service.approve_vendor(
            vendor_id=vendor_id,
            admin_id=current_user.id,
        )
    except AdminError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return {
        "message": "Vendor approved successfully",
        "vendor_id": vendor.id,
        "status": vendor.status.value,
        "approved_at": datetime.utcnow(),
        "approved_by": current_user.id,
    }


@router.patch("/admin/vendors/{vendor_id}/reject")
async def reject_vendor(
    vendor_id: uuid.UUID,
    reason: str = Query(..., min_length=5, max_length=500, description="Rejection reason"),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Reject a vendor.
    
    - **vendor_id**: Vendor UUID to reject
    - **reason**: Rejection reason (required)
    """
    admin_service = AdminService(db)
    
    try:
        vendor = await admin_service.reject_vendor(
            vendor_id=vendor_id,
            reason=reason,
            admin_id=current_user.id,
        )
    except AdminError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return {
        "message": "Vendor rejected",
        "vendor_id": vendor.id,
        "status": vendor.status.value,
        "reason": reason,
        "rejected_at": datetime.utcnow(),
        "rejected_by": current_user.id,
    }


@router.patch("/admin/vendors/{vendor_id}/suspend")
async def suspend_vendor(
    vendor_id: uuid.UUID,
    reason: str = Query(..., min_length=5, max_length=500, description="Suspension reason"),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Suspend a vendor.
    
    - **vendor_id**: Vendor UUID to suspend
    - **reason**: Suspension reason (required)
    """
    admin_service = AdminService(db)
    
    try:
        vendor = await admin_service.suspend_vendor(
            vendor_id=vendor_id,
            reason=reason,
            admin_id=current_user.id,
        )
    except AdminError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return {
        "message": "Vendor suspended",
        "vendor_id": vendor.id,
        "status": vendor.status.value,
        "reason": reason,
        "suspended_at": datetime.utcnow(),
        "suspended_by": current_user.id,
    }


@router.get("/admin/users")
async def get_all_users(
    role: Optional[str] = Query(None, pattern=r"^(customer|vendor|delivery|admin)$"),
    is_active: Optional[bool] = None,
    is_verified: Optional[bool] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get list of all users.
    
    Query parameters:
    - **role**: Filter by user role
    - **is_active**: Filter by active status
    - **is_verified**: Filter by verified status
    - **search**: Search by name, phone, or email
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    """
    admin_service = AdminService(db)
    
    filters = {}
    if role:
        filters["role"] = role
    if is_active is not None:
        filters["is_active"] = is_active
    if is_verified is not None:
        filters["is_verified"] = is_verified
    if search:
        filters["search"] = search
    
    try:
        result = await admin_service.get_all_users(
            filters=filters if filters else None,
            page=page,
            page_size=page_size,
        )
    except AdminError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return result


@router.get("/admin/orders")
async def get_all_orders(
    status: Optional[str] = Query(None, pattern=r"^(pending|accepted|preparing|ready|out_for_delivery|delivered|cancelled|refunded)$"),
    payment_status: Optional[str] = Query(None, pattern=r"^(pending|authorized|captured|failed|refunded)$"),
    vendor_id: Optional[uuid.UUID] = None,
    customer_id: Optional[uuid.UUID] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get list of all orders.
    
    Query parameters:
    - **status**: Filter by order status
    - **payment_status**: Filter by payment status
    - **vendor_id**: Filter by vendor
    - **customer_id**: Filter by customer
    - **from_date**: Filter from date (ISO format)
    - **to_date**: Filter to date (ISO format)
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    """
    admin_service = AdminService(db)
    
    filters = {}
    if status:
        filters["status"] = status
    if payment_status:
        filters["payment_status"] = payment_status
    if vendor_id:
        filters["vendor_id"] = vendor_id
    if customer_id:
        filters["customer_id"] = customer_id
    
    # Parse dates
    if from_date:
        try:
            filters["from_date"] = datetime.fromisoformat(from_date.replace("Z", "+00:00"))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid from_date format",
            )
    
    if to_date:
        try:
            filters["to_date"] = datetime.fromisoformat(to_date.replace("Z", "+00:00"))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid to_date format",
            )
    
    try:
        result = await admin_service.get_all_orders(
            filters=filters if filters else None,
            page=page,
            page_size=page_size,
        )
    except AdminError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return result


@router.get("/admin/disputes")
async def get_disputes(
    status: Optional[str] = Query(None, pattern=r"^(open|resolved)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get list of order disputes.
    
    Query parameters:
    - **status**: Filter by dispute status
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    """
    admin_service = AdminService(db)
    
    try:
        result = await admin_service.get_disputes(
            status=status,
            page=page,
            page_size=page_size,
        )
    except AdminError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return result


@router.patch("/admin/disputes/{dispute_id}/resolve")
async def resolve_dispute(
    dispute_id: str,
    resolution: str = Query(..., min_length=5, max_length=1000, description="Resolution details"),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Resolve an order dispute.
    
    - **dispute_id**: Dispute ID
    - **resolution**: Resolution details (required)
    """
    admin_service = AdminService(db)
    
    try:
        result = await admin_service.resolve_dispute(
            dispute_id=dispute_id,
            resolution=resolution,
            admin_id=current_user.id,
        )
    except AdminError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return result


@router.get("/admin/reports/financial")
async def get_financial_reports(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get financial reports.
    
    Query parameters:
    - **start_date**: Start date (ISO format, default: 30 days ago)
    - **end_date**: End date (ISO format, default: now)
    """
    admin_service = AdminService(db)
    
    # Parse dates
    parsed_start = None
    parsed_end = None
    
    if start_date:
        try:
            parsed_start = datetime.fromisoformat(start_date.replace("Z", "+00:00"))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid start_date format",
            )
    
    if end_date:
        try:
            parsed_end = datetime.fromisoformat(end_date.replace("Z", "+00:00"))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid end_date format",
            )
    
    try:
        result = await admin_service.get_financial_reports(
            start_date=parsed_start,
            end_date=parsed_end,
        )
    except AdminError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return result


@router.get("/admin/audit-logs")
async def get_audit_logs(
    user_id: Optional[uuid.UUID] = None,
    entity_type: Optional[str] = None,
    entity_id: Optional[uuid.UUID] = None,
    action: Optional[str] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get audit logs.
    
    Query parameters:
    - **user_id**: Filter by user
    - **entity_type**: Filter by entity type (product, order, vendor, etc.)
    - **entity_id**: Filter by entity ID
    - **action**: Filter by action (create, update, delete, etc.)
    - **from_date**: Filter from date (ISO format)
    - **to_date**: Filter to date (ISO format)
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 50, max: 100)
    """
    audit_service = AuditService(db)
    
    filters = {}
    if user_id:
        filters["user_id"] = user_id
    if entity_type:
        filters["entity_type"] = entity_type
    if entity_id:
        filters["entity_id"] = entity_id
    if action:
        filters["action"] = action
    
    # Parse dates
    if from_date:
        try:
            filters["from_date"] = datetime.fromisoformat(from_date.replace("Z", "+00:00"))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid from_date format",
            )
    
    if to_date:
        try:
            filters["to_date"] = datetime.fromisoformat(to_date.replace("Z", "+00:00"))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid to_date format",
            )
    
    try:
        result = await audit_service.get_audit_logs(
            filters=filters if filters else None,
            page=page,
            page_size=page_size,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    
    return result


@router.get("/admin/audit-logs/entity/{entity_type}/{entity_id}")
async def get_entity_history(
    entity_type: str,
    entity_id: uuid.UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get change history for a specific entity.
    
    - **entity_type**: Type of entity (product, order, vendor, etc.)
    - **entity_id**: Entity UUID
    """
    audit_service = AuditService(db)
    
    try:
        result = await audit_service.get_entity_history(
            entity_type=entity_type,
            entity_id=entity_id,
            page=page,
            page_size=page_size,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    
    return result
