"""
Order API endpoints for Opent hyperlocal marketplace.

Handles order lifecycle:
- Order creation (checkout)
- Order listing and details
- Order cancellation
- Order tracking
- Vendor order management
- Delivery assignment and OTP verification
"""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, get_current_user
from app.models.user import User
from app.schemas.order import (
    OrderCreate,
    OrderResponse,
    OrderListResponse,
    OrderFilterParams,
    OrderCancellationRequest,
    OrderAcceptRequest,
    OrderRejectionRequest,
    OrderStatusUpdate,
    OrderAssignDeliveryRequest,
    OrderTrackingResponse,
    DeliveryOTPVerify,
)
from app.schemas.common import MessageResponse
from app.services.order import OrderService, OrderError
from app.services.cart import CartService

router = APIRouter()


@router.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Create a new order from cart (checkout).
    
    - **vendor_id**: Vendor to order from
    - **items**: List of order items
    - **delivery_address**: Delivery address details
    - **delivery_slot_start**: Delivery window start
    - **delivery_slot_end**: Delivery window end
    - **payment_method**: Payment method (upi, card, wallet, cod)
    - **customer_notes**: Optional special instructions
    - **idempotency_key**: Client-generated key to prevent duplicates
    """
    order_service = OrderService(db)
    
    try:
        order = await order_service.create_order(
            user_id=current_user.id,
            order_data=order_data,
        )
    except OrderError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    
    return OrderResponse(
        id=order.id,
        order_number=order.order_number,
        customer_id=order.customer_id,
        vendor_id=order.vendor_id,
        delivery_person_id=order.delivery_person_id,
        status=order.status.value,
        subtotal=order.subtotal,
        delivery_fee=order.delivery_fee,
        discount=order.discount,
        tax=order.tax,
        total=order.total,
        payment_method=order.payment_method.value,
        payment_status=order.payment_status.value,
        payment_id=order.payment_id,
        delivery_address=order.delivery_address,
        delivery_slot_start=order.delivery_slot_start,
        delivery_slot_end=order.delivery_slot_end,
        delivery_otp=order.delivery_otp,
        customer_notes=order.customer_notes,
        placed_at=order.placed_at,
        accepted_at=order.accepted_at,
        delivered_at=order.delivered_at,
        cancelled_at=order.cancelled_at,
        cancellation_reason=order.cancellation_reason,
        idempotency_key=order.idempotency_key,
        created_at=order.created_at,
        updated_at=order.updated_at,
        items=[],  # Will be populated from relationships
        vendor_name=order.vendor.business_name if order.vendor else None,
        vendor_phone=order.vendor.user.phone if order.vendor and order.vendor.user else None,
        customer_name=current_user.full_name,
        delivery_person_name=None,
        delivery_person_phone=None,
        can_cancel=order.status.value in ["pending", "accepted", "preparing"],
        can_track=order.status.value not in ["pending", "cancelled", "refunded"],
    )


@router.get("/orders", response_model=OrderListResponse)
async def list_user_orders(
    status: Optional[str] = Query(None, pattern=r"^(pending|accepted|preparing|ready|out_for_delivery|delivered|cancelled|refunded)$"),
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    payment_status: Optional[str] = Query(None, pattern=r"^(pending|authorized|captured|failed|refunded)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get list of user's orders.
    
    Query parameters:
    - **status**: Filter by order status
    - **from_date**: Filter from date (ISO format)
    - **to_date**: Filter to date (ISO format)
    - **payment_status**: Filter by payment status
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    """
    order_service = OrderService(db)
    
    filters = OrderFilterParams(
        status=status,
        from_date=from_date,
        to_date=to_date,
        payment_status=payment_status,
        page=page,
        page_size=page_size,
    )
    
    orders, total = await order_service.get_user_orders(
        user_id=current_user.id,
        filters=filters,
    )
    
    order_responses = []
    for order in orders:
        order_responses.append(
            OrderResponse(
                id=order.id,
                order_number=order.order_number,
                customer_id=order.customer_id,
                vendor_id=order.vendor_id,
                delivery_person_id=order.delivery_person_id,
                status=order.status.value,
                subtotal=order.subtotal,
                delivery_fee=order.delivery_fee,
                discount=order.discount,
                tax=order.tax,
                total=order.total,
                payment_method=order.payment_method.value,
                payment_status=order.payment_status.value,
                payment_id=order.payment_id,
                delivery_address=order.delivery_address,
                delivery_slot_start=order.delivery_slot_start,
                delivery_slot_end=order.delivery_slot_end,
                delivery_otp=order.delivery_otp,
                customer_notes=order.customer_notes,
                placed_at=order.placed_at,
                accepted_at=order.accepted_at,
                delivered_at=order.delivered_at,
                cancelled_at=order.cancelled_at,
                cancellation_reason=order.cancellation_reason,
                idempotency_key=order.idempotency_key,
                created_at=order.created_at,
                updated_at=order.updated_at,
                items=[],  # Simplified for list view
                vendor_name=order.vendor.business_name if order.vendor else None,
                vendor_phone=order.vendor.user.phone if order.vendor and order.vendor.user else None,
                customer_name=current_user.full_name,
                delivery_person_name=None,
                delivery_person_phone=None,
                can_cancel=order.status.value in ["pending", "accepted", "preparing"],
                can_track=order.status.value not in ["pending", "cancelled", "refunded"],
            )
        )
    
    return OrderListResponse(
        items=order_responses,
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size,
    )


@router.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get order details by ID.
    
    - **order_id**: Order UUID
    """
    order_service = OrderService(db)
    order = await order_service.get_order_by_id(order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )
    
    # Check authorization (customer or vendor)
    if order.customer_id != current_user.id and order.vendor_id != current_user.id:
        # Check if user is delivery person
        if order.delivery_person_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to view this order",
            )
    
    return OrderResponse(
        id=order.id,
        order_number=order.order_number,
        customer_id=order.customer_id,
        vendor_id=order.vendor_id,
        delivery_person_id=order.delivery_person_id,
        status=order.status.value,
        subtotal=order.subtotal,
        delivery_fee=order.delivery_fee,
        discount=order.discount,
        tax=order.tax,
        total=order.total,
        payment_method=order.payment_method.value,
        payment_status=order.payment_status.value,
        payment_id=order.payment_id,
        delivery_address=order.delivery_address,
        delivery_slot_start=order.delivery_slot_start,
        delivery_slot_end=order.delivery_slot_end,
        delivery_otp=order.delivery_otp,
        customer_notes=order.customer_notes,
        placed_at=order.placed_at,
        accepted_at=order.accepted_at,
        delivered_at=order.delivered_at,
        cancelled_at=order.cancelled_at,
        cancellation_reason=order.cancellation_reason,
        idempotency_key=order.idempotency_key,
        created_at=order.created_at,
        updated_at=order.updated_at,
        items=[],  # Populate from order.items
        vendor_name=order.vendor.business_name if order.vendor else None,
        vendor_phone=order.vendor.user.phone if order.vendor and order.vendor.user else None,
        customer_name=order.customer.full_name if order.customer else None,
        delivery_person_name=order.delivery_person.full_name if order.delivery_person else None,
        delivery_person_phone=order.delivery_person.phone if order.delivery_person else None,
        can_cancel=order.status.value in ["pending", "accepted", "preparing"],
        can_track=order.status.value not in ["pending", "cancelled", "refunded"],
    )


@router.patch("/orders/{order_id}/cancel", response_model=OrderResponse)
async def cancel_order(
    order_id: uuid.UUID,
    cancel_data: OrderCancellationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Cancel an order.
    
    - **order_id**: Order UUID to cancel
    - **reason**: Cancellation reason
    """
    order_service = OrderService(db)
    
    try:
        order = await order_service.cancel_order(
            order_id=order_id,
            user_id=current_user.id,
            reason=cancel_data.reason,
            cancelled_by=cancel_data.cancelled_by,
        )
    except OrderError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return OrderResponse(
        id=order.id,
        order_number=order.order_number,
        customer_id=order.customer_id,
        vendor_id=order.vendor_id,
        delivery_person_id=order.delivery_person_id,
        status=order.status.value,
        subtotal=order.subtotal,
        delivery_fee=order.delivery_fee,
        discount=order.discount,
        tax=order.tax,
        total=order.total,
        payment_method=order.payment_method.value,
        payment_status=order.payment_status.value,
        payment_id=order.payment_id,
        delivery_address=order.delivery_address,
        delivery_slot_start=order.delivery_slot_start,
        delivery_slot_end=order.delivery_slot_end,
        delivery_otp=order.delivery_otp,
        customer_notes=order.customer_notes,
        placed_at=order.placed_at,
        accepted_at=order.accepted_at,
        delivered_at=order.delivered_at,
        cancelled_at=order.cancelled_at,
        cancellation_reason=order.cancellation_reason,
        idempotency_key=order.idempotency_key,
        created_at=order.created_at,
        updated_at=order.updated_at,
        items=[],
        vendor_name=order.vendor.business_name if order.vendor else None,
        vendor_phone=order.vendor.user.phone if order.vendor and order.vendor.user else None,
        customer_name=order.customer.full_name if order.customer else None,
        delivery_person_name=order.delivery_person.full_name if order.delivery_person else None,
        delivery_person_phone=order.delivery_person.phone if order.delivery_person else None,
        can_cancel=False,
        can_track=False,
    )


@router.get("/orders/{order_id}/track", response_model=OrderTrackingResponse)
async def track_order(
    order_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get order tracking information.
    
    - **order_id**: Order UUID to track
    """
    order_service = OrderService(db)
    
    try:
        tracking_info = await order_service.get_order_tracking(order_id)
    except OrderError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": e.code, "message": e.message},
        )
    
    return OrderTrackingResponse(**tracking_info)


# Vendor Order Management Endpoints

@router.get("/vendors/me/orders", response_model=OrderListResponse)
async def list_vendor_orders(
    status: Optional[str] = Query(None, pattern=r"^(pending|accepted|preparing|ready|out_for_delivery|delivered|cancelled|refunded)$"),
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    payment_status: Optional[str] = Query(None, pattern=r"^(pending|authorized|captured|failed|refunded)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get list of orders for the authenticated vendor.
    
    Query parameters:
    - **status**: Filter by order status
    - **from_date**: Filter from date (ISO format)
    - **to_date**: Filter to date (ISO format)
    - **payment_status**: Filter by payment status
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    """
    # Verify user has vendor profile
    if not current_user.vendor_profile:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not a vendor",
        )
    
    order_service = OrderService(db)
    
    filters = OrderFilterParams(
        status=status,
        from_date=from_date,
        to_date=to_date,
        payment_status=payment_status,
        page=page,
        page_size=page_size,
    )
    
    orders, total = await order_service.get_vendor_orders(
        vendor_id=current_user.vendor_profile.id,
        filters=filters,
    )
    
    order_responses = []
    for order in orders:
        order_responses.append(
            OrderResponse(
                id=order.id,
                order_number=order.order_number,
                customer_id=order.customer_id,
                vendor_id=order.vendor_id,
                delivery_person_id=order.delivery_person_id,
                status=order.status.value,
                subtotal=order.subtotal,
                delivery_fee=order.delivery_fee,
                discount=order.discount,
                tax=order.tax,
                total=order.total,
                payment_method=order.payment_method.value,
                payment_status=order.payment_status.value,
                payment_id=order.payment_id,
                delivery_address=order.delivery_address,
                delivery_slot_start=order.delivery_slot_start,
                delivery_slot_end=order.delivery_slot_end,
                delivery_otp=order.delivery_otp,
                customer_notes=order.customer_notes,
                placed_at=order.placed_at,
                accepted_at=order.accepted_at,
                delivered_at=order.delivered_at,
                cancelled_at=order.cancelled_at,
                cancellation_reason=order.cancellation_reason,
                idempotency_key=order.idempotency_key,
                created_at=order.created_at,
                updated_at=order.updated_at,
                items=[],
                vendor_name=current_user.vendor_profile.business_name,
                vendor_phone=current_user.phone,
                customer_name=order.customer.full_name if order.customer else None,
                delivery_person_name=order.delivery_person.full_name if order.delivery_person else None,
                delivery_person_phone=order.delivery_person.phone if order.delivery_person else None,
                can_cancel=order.status.value in ["pending", "accepted", "preparing"],
                can_track=order.status.value not in ["pending", "cancelled", "refunded"],
            )
        )
    
    return OrderListResponse(
        items=order_responses,
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size,
    )


@router.patch("/vendors/me/orders/{order_id}/accept", response_model=OrderResponse)
async def accept_order(
    order_id: uuid.UUID,
    accept_data: Optional[OrderAcceptRequest] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Vendor accepts a pending order.
    
    - **order_id**: Order UUID to accept
    - **estimated_ready_time**: Optional estimated ready time
    """
    if not current_user.vendor_profile:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not a vendor",
        )
    
    order_service = OrderService(db)
    
    try:
        order = await order_service.accept_order(
            order_id=order_id,
            vendor_id=current_user.vendor_profile.id,
            estimated_ready_time=accept_data.estimated_ready_time if accept_data else None,
        )
    except OrderError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return OrderResponse(
        id=order.id,
        order_number=order.order_number,
        customer_id=order.customer_id,
        vendor_id=order.vendor_id,
        delivery_person_id=order.delivery_person_id,
        status=order.status.value,
        subtotal=order.subtotal,
        delivery_fee=order.delivery_fee,
        discount=order.discount,
        tax=order.tax,
        total=order.total,
        payment_method=order.payment_method.value,
        payment_status=order.payment_status.value,
        payment_id=order.payment_id,
        delivery_address=order.delivery_address,
        delivery_slot_start=order.delivery_slot_start,
        delivery_slot_end=order.delivery_slot_end,
        delivery_otp=order.delivery_otp,
        customer_notes=order.customer_notes,
        placed_at=order.placed_at,
        accepted_at=order.accepted_at,
        delivered_at=order.delivered_at,
        cancelled_at=order.cancelled_at,
        cancellation_reason=order.cancellation_reason,
        idempotency_key=order.idempotency_key,
        created_at=order.created_at,
        updated_at=order.updated_at,
        items=[],
        vendor_name=current_user.vendor_profile.business_name,
        vendor_phone=current_user.phone,
        customer_name=order.customer.full_name if order.customer else None,
        delivery_person_name=order.delivery_person.full_name if order.delivery_person else None,
        delivery_person_phone=order.delivery_person.phone if order.delivery_person else None,
        can_cancel=True,
        can_track=True,
    )


@router.patch("/vendors/me/orders/{order_id}/reject", response_model=OrderResponse)
async def reject_order(
    order_id: uuid.UUID,
    reject_data: OrderRejectionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Vendor rejects a pending order.
    
    - **order_id**: Order UUID to reject
    - **reason**: Rejection reason (required)
    """
    if not current_user.vendor_profile:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not a vendor",
        )
    
    order_service = OrderService(db)
    
    try:
        order = await order_service.reject_order(
            order_id=order_id,
            vendor_id=current_user.vendor_profile.id,
            reason=reject_data.reason,
        )
    except OrderError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return OrderResponse(
        id=order.id,
        order_number=order.order_number,
        customer_id=order.customer_id,
        vendor_id=order.vendor_id,
        delivery_person_id=order.delivery_person_id,
        status=order.status.value,
        subtotal=order.subtotal,
        delivery_fee=order.delivery_fee,
        discount=order.discount,
        tax=order.tax,
        total=order.total,
        payment_method=order.payment_method.value,
        payment_status=order.payment_status.value,
        payment_id=order.payment_id,
        delivery_address=order.delivery_address,
        delivery_slot_start=order.delivery_slot_start,
        delivery_slot_end=order.delivery_slot_end,
        delivery_otp=order.delivery_otp,
        customer_notes=order.customer_notes,
        placed_at=order.placed_at,
        accepted_at=order.accepted_at,
        delivered_at=order.delivered_at,
        cancelled_at=order.cancelled_at,
        cancellation_reason=order.cancellation_reason,
        idempotency_key=order.idempotency_key,
        created_at=order.created_at,
        updated_at=order.updated_at,
        items=[],
        vendor_name=current_user.vendor_profile.business_name,
        vendor_phone=current_user.phone,
        customer_name=order.customer.full_name if order.customer else None,
        delivery_person_name=order.delivery_person.full_name if order.delivery_person else None,
        delivery_person_phone=order.delivery_person.phone if order.delivery_person else None,
        can_cancel=False,
        can_track=False,
    )


@router.patch("/vendors/me/orders/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: uuid.UUID,
    status_data: OrderStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update order status (vendor only).
    
    Valid transitions:
    - pending → accepted/preparing/cancelled
    - accepted → preparing/ready/cancelled
    - preparing → ready/cancelled
    - ready → out_for_delivery/cancelled
    - out_for_delivery → delivered/cancelled
    
    - **order_id**: Order UUID
    - **status**: New status
    - **reason**: Optional reason for the status change
    """
    if not current_user.vendor_profile:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not a vendor",
        )
    
    order_service = OrderService(db)
    
    # Verify order belongs to vendor
    order = await order_service.get_order_by_id(order_id)
    if not order or order.vendor_id != current_user.vendor_profile.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )
    
    try:
        order = await order_service.update_order_status(
            order_id=order_id,
            status=status_data.status,
            user_id=current_user.id,
        )
    except OrderError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return OrderResponse(
        id=order.id,
        order_number=order.order_number,
        customer_id=order.customer_id,
        vendor_id=order.vendor_id,
        delivery_person_id=order.delivery_person_id,
        status=order.status.value,
        subtotal=order.subtotal,
        delivery_fee=order.delivery_fee,
        discount=order.discount,
        tax=order.tax,
        total=order.total,
        payment_method=order.payment_method.value,
        payment_status=order.payment_status.value,
        payment_id=order.payment_id,
        delivery_address=order.delivery_address,
        delivery_slot_start=order.delivery_slot_start,
        delivery_slot_end=order.delivery_slot_end,
        delivery_otp=order.delivery_otp,
        customer_notes=order.customer_notes,
        placed_at=order.placed_at,
        accepted_at=order.accepted_at,
        delivered_at=order.delivered_at,
        cancelled_at=order.cancelled_at,
        cancellation_reason=order.cancellation_reason,
        idempotency_key=order.idempotency_key,
        created_at=order.created_at,
        updated_at=order.updated_at,
        items=[],
        vendor_name=current_user.vendor_profile.business_name,
        vendor_phone=current_user.phone,
        customer_name=order.customer.full_name if order.customer else None,
        delivery_person_name=order.delivery_person.full_name if order.delivery_person else None,
        delivery_person_phone=order.delivery_person.phone if order.delivery_person else None,
        can_cancel=order.status.value in ["pending", "accepted", "preparing"],
        can_track=order.status.value not in ["pending", "cancelled", "refunded"],
    )


@router.patch("/vendors/me/orders/{order_id}/assign-delivery", response_model=OrderResponse)
async def assign_delivery_person(
    order_id: uuid.UUID,
    assign_data: OrderAssignDeliveryRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Assign a delivery person to an order.
    
    - **order_id**: Order UUID
    - **delivery_person_id**: Delivery person user UUID
    """
    if not current_user.vendor_profile:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not a vendor",
        )
    
    order_service = OrderService(db)
    
    # Verify order belongs to vendor
    order = await order_service.get_order_by_id(order_id)
    if not order or order.vendor_id != current_user.vendor_profile.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )
    
    try:
        order = await order_service.assign_delivery_person(
            order_id=order_id,
            delivery_person_id=assign_data.delivery_person_id,
        )
    except OrderError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return OrderResponse(
        id=order.id,
        order_number=order.order_number,
        customer_id=order.customer_id,
        vendor_id=order.vendor_id,
        delivery_person_id=order.delivery_person_id,
        status=order.status.value,
        subtotal=order.subtotal,
        delivery_fee=order.delivery_fee,
        discount=order.discount,
        tax=order.tax,
        total=order.total,
        payment_method=order.payment_method.value,
        payment_status=order.payment_status.value,
        payment_id=order.payment_id,
        delivery_address=order.delivery_address,
        delivery_slot_start=order.delivery_slot_start,
        delivery_slot_end=order.delivery_slot_end,
        delivery_otp=order.delivery_otp,
        customer_notes=order.customer_notes,
        placed_at=order.placed_at,
        accepted_at=order.accepted_at,
        delivered_at=order.delivered_at,
        cancelled_at=order.cancelled_at,
        cancellation_reason=order.cancellation_reason,
        idempotency_key=order.idempotency_key,
        created_at=order.created_at,
        updated_at=order.updated_at,
        items=[],
        vendor_name=current_user.vendor_profile.business_name,
        vendor_phone=current_user.phone,
        customer_name=order.customer.full_name if order.customer else None,
        delivery_person_name=order.delivery_person.full_name if order.delivery_person else None,
        delivery_person_phone=order.delivery_person.phone if order.delivery_person else None,
        can_cancel=order.status.value in ["pending", "accepted", "preparing"],
        can_track=order.status.value not in ["pending", "cancelled", "refunded"],
    )


@router.post("/delivery/orders/{order_id}/verify-otp", response_model=MessageResponse)
async def verify_delivery_otp(
    order_id: uuid.UUID,
    otp_data: DeliveryOTPVerify,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Verify delivery OTP and complete the order.
    
    - **order_id**: Order UUID
    - **otp**: 4-digit delivery OTP
    - **photo_proof_url**: Optional delivery photo proof URL
    """
    order_service = OrderService(db)
    
    try:
        is_valid, order = await order_service.verify_delivery_otp(
            order_id=order_id,
            otp=otp_data.otp,
        )
    except OrderError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP",
        )
    
    return MessageResponse(message="Delivery verified successfully")
