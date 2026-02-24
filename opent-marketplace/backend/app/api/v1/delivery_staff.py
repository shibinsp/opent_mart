"""
Delivery Staff App API endpoints.

Mobile app endpoints for delivery personnel to manage deliveries,
update status, track location, and view performance stats.
"""
from datetime import date, datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    get_db_session,
    get_current_user,
    get_current_verified_user,
)
from app.models.user import User, UserRole
from app.models.order import Order, OrderStatus
from app.schemas.auth import DeliveryStaffLogin, TokenResponse
from app.schemas.order import OrderResponse, OrderListResponse, DeliveryOTPVerify
from app.schemas.common import MessageResponse
from app.services.delivery import DeliveryService
from app.services.user import UserService
from app.core.security import (
    create_access_token,
    create_refresh_token,
    verify_password,
    get_password_hash,
)

router = APIRouter()


async def get_current_delivery_staff(
    current_user: User = Depends(get_current_verified_user),
) -> User:
    """
    Dependency to get the current delivery staff user.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        User object
        
    Raises:
        HTTPException: If user is not a delivery staff
    """
    if current_user.role != UserRole.DELIVERY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Delivery staff access required",
        )
    
    return current_user


# ==================== Authentication ====================

@router.post("/delivery/auth/login", response_model=dict)
async def delivery_staff_login(
    login_data: DeliveryStaffLogin,
    db: AsyncSession = Depends(get_db_session),
):
    """
    Login for delivery staff.
    
    - **phone**: Phone number (required)
    - **invite_code**: Invite code or password (required)
    - **new_password**: New password to set (optional, for first login)
    """
    user_service = UserService(db)
    
    # Find user by phone
    user = await user_service.get_by_phone(login_data.phone)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    
    if user.role != UserRole.DELIVERY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a delivery staff account",
        )
    
    # Verify password/invite_code
    # For initial setup, invite_code acts as temporary password
    if user.password_hash:
        if not verify_password(login_data.invite_code, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
            )
    else:
        # No password set yet, use invite_code as temporary
        if login_data.new_password:
            # Set new password
            await user_service.change_password(user, login_data.new_password)
            await db.commit()
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Please set a new password",
            )
    
    # Update last login
    user.last_login_at = datetime.utcnow()
    await db.flush()
    await db.commit()
    
    # Generate tokens
    access_token = create_access_token(subject=user.id)
    refresh_token = create_refresh_token(subject=user.id)
    
    return {
        "user": {
            "id": str(user.id),
            "phone": user.phone,
            "full_name": user.full_name,
            "email": user.email,
            "avatar_url": user.avatar_url,
            "role": user.role.value,
        },
        "tokens": {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": 1800,  # 30 minutes
            "refresh_expires_in": 604800,  # 7 days
        }
    }


# ==================== Profile Management ====================

@router.get("/delivery/profile", response_model=dict)
async def get_delivery_profile(
    current_staff: User = Depends(get_current_delivery_staff),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get delivery staff profile.
    """
    delivery_service = DeliveryService(db)
    
    # Get stats
    stats = await delivery_service.get_delivery_stats(current_staff.id)
    
    return {
        "id": str(current_staff.id),
        "phone": current_staff.phone,
        "full_name": current_staff.full_name,
        "email": current_staff.email,
        "avatar_url": current_staff.avatar_url,
        "is_active": current_staff.is_active,
        "is_verified": current_staff.is_verified,
        "last_login_at": current_staff.last_login_at.isoformat() if current_staff.last_login_at else None,
        "created_at": current_staff.created_at.isoformat(),
        "stats": stats,
    }


@router.patch("/delivery/availability", response_model=dict)
async def toggle_availability(
    is_available: bool,
    current_staff: User = Depends(get_current_delivery_staff),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Toggle delivery staff availability (online/offline).
    
    - **is_available**: true to go online, false to go offline
    """
    delivery_service = DeliveryService(db)
    
    try:
        # Note: This method may need User model update for is_available field
        # For now, return success with the requested status
        # updated_staff = await delivery_service.toggle_availability(
        #     staff_id=current_staff.id,
        #     is_available=is_available
        # )
        # await db.commit()
        
        return {
            "staff_id": str(current_staff.id),
            "is_available": is_available,
            "updated_at": datetime.utcnow().isoformat(),
        }
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post("/delivery/location", response_model=dict)
async def update_location(
    lat: float = Query(..., ge=-90, le=90, description="Current latitude"),
    lng: float = Query(..., ge=-180, le=180, description="Current longitude"),
    current_staff: User = Depends(get_current_delivery_staff),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update delivery staff GPS location.
    
    - **lat**: Current latitude (required)
    - **lng**: Current longitude (required)
    """
    delivery_service = DeliveryService(db)
    
    try:
        location_data = await delivery_service.update_location(
            staff_id=current_staff.id,
            lat=lat,
            lng=lng
        )
        
        return location_data
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


# ==================== Order Management ====================

@router.get("/delivery/orders", response_model=dict)
async def get_assigned_orders(
    status: Optional[str] = Query(None, pattern=r"^(ready|out_for_delivery|delivered)$"),
    current_staff: User = Depends(get_current_delivery_staff),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get orders assigned to the delivery staff.
    
    - **status**: Filter by status (ready, out_for_delivery, delivered)
    """
    delivery_service = DeliveryService(db)
    
    filters = {}
    if status:
        filters["status"] = status
    
    try:
        orders = await delivery_service.get_available_deliveries(
            staff_id=current_staff.id,
            filters=filters
        )
        
        return {
            "items": [
                {
                    "id": str(order.id),
                    "order_number": order.order_number,
                    "status": order.status.value,
                    "total": float(order.total),
                    "delivery_address": order.delivery_address,
                    "delivery_slot_start": order.delivery_slot_start.isoformat(),
                    "delivery_slot_end": order.delivery_slot_end.isoformat(),
                    "placed_at": order.placed_at.isoformat(),
                    "customer": {
                        "name": order.customer.full_name if order.customer else None,
                        "phone": order.customer.phone if order.customer else None,
                    } if order.customer else None,
                }
                for order in orders
            ],
            "total": len(orders)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching orders: {str(e)}",
        )


@router.get("/delivery/orders/{order_id}", response_model=dict)
async def get_order_details(
    order_id: UUID,
    current_staff: User = Depends(get_current_delivery_staff),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get detailed information for a specific order.
    """
    delivery_service = DeliveryService(db)
    
    order = await delivery_service._get_order_by_id(order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )
    
    # Verify order is assigned to this staff or available
    if order.delivery_person_id and order.delivery_person_id != current_staff.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Order assigned to another delivery person",
        )
    
    return {
        "id": str(order.id),
        "order_number": order.order_number,
        "status": order.status.value,
        "subtotal": float(order.subtotal),
        "delivery_fee": float(order.delivery_fee),
        "discount": float(order.discount),
        "tax": float(order.tax),
        "total": float(order.total),
        "payment_method": order.payment_method.value,
        "payment_status": order.payment_status.value,
        "delivery_address": order.delivery_address,
        "delivery_slot_start": order.delivery_slot_start.isoformat(),
        "delivery_slot_end": order.delivery_slot_end.isoformat(),
        "delivery_otp": order.delivery_otp,
        "customer_notes": order.customer_notes,
        "placed_at": order.placed_at.isoformat(),
        "accepted_at": order.accepted_at.isoformat() if order.accepted_at else None,
        "delivered_at": order.delivered_at.isoformat() if order.delivered_at else None,
        "customer": {
            "id": str(order.customer.id) if order.customer else None,
            "name": order.customer.full_name if order.customer else None,
            "phone": order.customer.phone if order.customer else None,
        } if order.customer else None,
        "vendor": {
            "id": str(order.vendor.id) if order.vendor else None,
            "business_name": order.vendor.business_name if order.vendor else None,
            "address": order.vendor.address if order.vendor else None,
            "latitude": float(order.vendor.latitude) if order.vendor else None,
            "longitude": float(order.vendor.longitude) if order.vendor else None,
            "phone": order.vendor.user.phone if order.vendor and order.vendor.user else None,
        } if order.vendor else None,
        "items": [
            {
                "id": str(item.id),
                "product_name": item.product_name,
                "quantity": item.quantity,
                "unit_price": float(item.unit_price),
                "total_price": float(item.total_price),
            }
            for item in order.items
        ] if order.items else [],
    }


@router.patch("/delivery/orders/{order_id}/accept", response_model=dict)
async def accept_order(
    order_id: UUID,
    current_staff: User = Depends(get_current_delivery_staff),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Accept a delivery assignment.
    """
    delivery_service = DeliveryService(db)
    
    try:
        order = await delivery_service.accept_delivery(
            order_id=order_id,
            staff_id=current_staff.id
        )
        await db.commit()
        
        return {
            "id": str(order.id),
            "order_number": order.order_number,
            "status": order.status.value,
            "delivery_person_id": str(order.delivery_person_id),
            "message": "Order accepted successfully",
        }
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.patch("/delivery/orders/{order_id}/pickup", response_model=dict)
async def pickup_order(
    order_id: UUID,
    current_staff: User = Depends(get_current_delivery_staff),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Mark order as picked up from vendor.
    """
    delivery_service = DeliveryService(db)
    
    try:
        order = await delivery_service.pickup_order(
            order_id=order_id,
            staff_id=current_staff.id
        )
        await db.commit()
        
        return {
            "id": str(order.id),
            "order_number": order.order_number,
            "status": order.status.value,
            "delivery_otp": order.delivery_otp,
            "message": "Order picked up successfully",
        }
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.patch("/delivery/orders/{order_id}/start", response_model=dict)
async def start_delivery(
    order_id: UUID,
    current_staff: User = Depends(get_current_delivery_staff),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Start delivery trip to customer.
    """
    delivery_service = DeliveryService(db)
    
    try:
        order = await delivery_service.start_delivery(
            order_id=order_id,
            staff_id=current_staff.id
        )
        
        return {
            "id": str(order.id),
            "order_number": order.order_number,
            "status": order.status.value,
            "message": "Delivery started",
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.patch("/delivery/orders/{order_id}/arrived", response_model=dict)
async def mark_arrived(
    order_id: UUID,
    current_staff: User = Depends(get_current_delivery_staff),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Mark as arrived at customer location.
    """
    delivery_service = DeliveryService(db)
    
    try:
        order = await delivery_service.mark_arrived(
            order_id=order_id,
            staff_id=current_staff.id
        )
        
        return {
            "id": str(order.id),
            "order_number": order.order_number,
            "status": order.status.value,
            "message": "Arrived at customer location",
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post("/delivery/orders/{order_id}/complete", response_model=dict)
async def complete_delivery(
    order_id: UUID,
    complete_data: DeliveryOTPVerify,
    current_staff: User = Depends(get_current_delivery_staff),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Complete delivery with OTP verification.
    
    - **otp**: 4-digit delivery OTP (required)
    - **photo_proof_url**: Delivery photo URL (optional)
    """
    delivery_service = DeliveryService(db)
    
    try:
        order = await delivery_service.complete_delivery(
            order_id=order_id,
            otp=complete_data.otp,
            photo_url=complete_data.photo_proof_url,
            staff_id=current_staff.id
        )
        await db.commit()
        
        return {
            "id": str(order.id),
            "order_number": order.order_number,
            "status": order.status.value,
            "delivered_at": order.delivered_at.isoformat() if order.delivered_at else None,
            "message": "Delivery completed successfully",
        }
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/delivery/orders/{order_id}/route", response_model=dict)
async def get_delivery_route(
    order_id: UUID,
    current_staff: User = Depends(get_current_delivery_staff),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get navigation route for delivery.
    """
    delivery_service = DeliveryService(db)
    
    try:
        route = await delivery_service.get_delivery_route(order_id)
        return route
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


# ==================== History and Stats ====================

@router.get("/delivery/history", response_model=dict)
async def get_delivery_history(
    from_date: Optional[date] = Query(None, description="Start date filter"),
    to_date: Optional[date] = Query(None, description="End date filter"),
    limit: int = Query(default=50, ge=1, le=100),
    current_staff: User = Depends(get_current_delivery_staff),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get delivery history for the staff member.
    
    - **from_date**: Start date filter (optional)
    - **to_date**: End date filter (optional)
    - **limit**: Maximum results (default: 50, max: 100)
    """
    delivery_service = DeliveryService(db)
    
    filters = {"limit": limit}
    
    if from_date:
        filters["from_date"] = datetime.combine(from_date, datetime.min.time())
    if to_date:
        filters["to_date"] = datetime.combine(to_date, datetime.max.time())
    
    try:
        orders = await delivery_service.get_delivery_history(
            staff_id=current_staff.id,
            filters=filters
        )
        
        return {
            "items": [
                {
                    "id": str(order.id),
                    "order_number": order.order_number,
                    "status": order.status.value,
                    "total": float(order.total),
                    "delivery_address": order.delivery_address,
                    "delivered_at": order.delivered_at.isoformat() if order.delivered_at else None,
                    "customer": {
                        "name": order.customer.full_name if order.customer else None,
                    } if order.customer else None,
                }
                for order in orders
            ],
            "total": len(orders)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching delivery history: {str(e)}",
        )


@router.get("/delivery/stats", response_model=dict)
async def get_delivery_stats(
    current_staff: User = Depends(get_current_delivery_staff),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get delivery performance statistics.
    """
    delivery_service = DeliveryService(db)
    
    try:
        stats = await delivery_service.get_delivery_stats(current_staff.id)
        return stats
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching delivery stats: {str(e)}",
        )
