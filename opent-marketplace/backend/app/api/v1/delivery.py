"""
Delivery management endpoints for vendors.

Provides CRUD operations for delivery staff and delivery slots management.
"""
from datetime import date, time
from typing import Optional, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    get_db_session,
    get_current_user,
    get_current_verified_user,
)
from app.models.user import User, UserRole
from app.models.vendor import Vendor
from app.schemas.delivery_slot import (
    DeliverySlotCreate,
    DeliverySlotUpdate,
    DeliverySlotResponse,
    DeliverySlotListResponse,
    DeliverySlotBulkCreate,
)
from app.schemas.common import MessageResponse
from app.services.delivery import DeliveryService
from app.services.delivery_slot import DeliverySlotService

router = APIRouter()


async def get_current_vendor(
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db_session),
) -> Vendor:
    """
    Dependency to get the current user's vendor profile.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Vendor object
        
    Raises:
        HTTPException: If user is not a vendor
    """
    if current_user.role != UserRole.VENDOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vendor access required",
        )
    
    from app.services.vendor import VendorService
    vendor_service = VendorService(db)
    vendor = await vendor_service.get_vendor_by_user_id(current_user.id)
    
    if not vendor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor profile not found",
        )
    
    return vendor


# ==================== Delivery Staff Management ====================

@router.post("/vendors/me/delivery-staff", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_delivery_staff(
    staff_data: dict,
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Add a new delivery staff member.
    
    - **phone**: Phone number (required)
    - **full_name**: Full name (required)
    - **password**: Initial password (optional, auto-generated if not provided)
    - **email**: Email address (optional)
    """
    delivery_service = DeliveryService(db)
    
    try:
        staff = await delivery_service.create_delivery_staff(
            vendor_id=current_vendor.id,
            staff_data=staff_data
        )
        await db.commit()
        
        return {
            "id": str(staff.id),
            "phone": staff.phone,
            "full_name": staff.full_name,
            "email": staff.email,
            "role": staff.role.value,
            "is_active": staff.is_active,
            "created_at": staff.created_at.isoformat(),
        }
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/vendors/me/delivery-staff", response_model=dict)
async def list_delivery_staff(
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    List all delivery staff for the current vendor.
    """
    delivery_service = DeliveryService(db)
    
    try:
        staff_list = await delivery_service.get_vendor_delivery_staff(
            vendor_id=current_vendor.id
        )
        
        return {
            "items": [
                {
                    "id": str(staff.id),
                    "phone": staff.phone,
                    "full_name": staff.full_name,
                    "email": staff.email,
                    "avatar_url": staff.avatar_url,
                    "is_active": staff.is_active,
                    "created_at": staff.created_at.isoformat(),
                }
                for staff in staff_list
            ],
            "total": len(staff_list)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching delivery staff: {str(e)}",
        )


@router.get("/vendors/me/delivery-staff/{staff_id}", response_model=dict)
async def get_delivery_staff(
    staff_id: UUID,
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get delivery staff details by ID.
    """
    delivery_service = DeliveryService(db)
    
    staff = await delivery_service.get_delivery_staff_by_id(staff_id)
    
    if not staff:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery staff not found",
        )
    
    # Verify staff belongs to this vendor (check through orders)
    vendor_staff = await delivery_service.get_vendor_delivery_staff(current_vendor.id)
    if staff not in vendor_staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Delivery staff not associated with this vendor",
        )
    
    return {
        "id": str(staff.id),
        "phone": staff.phone,
        "full_name": staff.full_name,
        "email": staff.email,
        "avatar_url": staff.avatar_url,
        "is_active": staff.is_active,
        "is_verified": staff.is_verified,
        "created_at": staff.created_at.isoformat(),
        "updated_at": staff.updated_at.isoformat(),
    }


@router.put("/vendors/me/delivery-staff/{staff_id}", response_model=dict)
async def update_delivery_staff(
    staff_id: UUID,
    update_data: dict,
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update delivery staff information.
    
    - **full_name**: Full name (optional)
    - **email**: Email address (optional)
    - **avatar_url**: Profile photo URL (optional)
    - **password**: New password (optional)
    """
    delivery_service = DeliveryService(db)
    
    # Verify staff belongs to this vendor
    staff = await delivery_service.get_delivery_staff_by_id(staff_id)
    if not staff:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery staff not found",
        )
    
    try:
        updated_staff = await delivery_service.update_delivery_staff(
            staff_id=staff_id,
            update_data=update_data
        )
        await db.commit()
        
        return {
            "id": str(updated_staff.id),
            "phone": updated_staff.phone,
            "full_name": updated_staff.full_name,
            "email": updated_staff.email,
            "avatar_url": updated_staff.avatar_url,
            "is_active": updated_staff.is_active,
            "updated_at": updated_staff.updated_at.isoformat(),
        }
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete("/vendors/me/delivery-staff/{staff_id}", response_model=MessageResponse)
async def delete_delivery_staff(
    staff_id: UUID,
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Remove a delivery staff member (soft delete).
    """
    delivery_service = DeliveryService(db)
    
    # Verify staff exists
    staff = await delivery_service.get_delivery_staff_by_id(staff_id)
    if not staff:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery staff not found",
        )
    
    try:
        await delivery_service.delete_delivery_staff(staff_id)
        await db.commit()
        
        return MessageResponse(message="Delivery staff removed successfully")
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


# ==================== Delivery Slots Management ====================

@router.post("/vendors/me/delivery-slots", response_model=DeliverySlotResponse, status_code=status.HTTP_201_CREATED)
async def create_delivery_slot(
    slot_data: DeliverySlotCreate,
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Create a new delivery slot.
    
    - **slot_date**: Date of the slot (required)
    - **start_time**: Start time (required)
    - **end_time**: End time (required)
    - **max_orders**: Maximum orders for this slot (required)
    """
    slot_service = DeliverySlotService(db)
    
    try:
        slot = await slot_service.create_slot(
            vendor_id=current_vendor.id,
            slot_data={
                "slot_date": slot_data.slot_date,
                "start_time": slot_data.start_time,
                "end_time": slot_data.end_time,
                "max_orders": slot_data.max_orders,
            }
        )
        await db.commit()
        
        return DeliverySlotResponse.model_validate(slot)
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/vendors/me/delivery-slots", response_model=DeliverySlotListResponse)
async def list_delivery_slots(
    slot_date: Optional[date] = Query(None, description="Filter by specific date"),
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    List delivery slots for the current vendor.
    
    - **slot_date**: Optional date filter (YYYY-MM-DD)
    """
    slot_service = DeliverySlotService(db)
    
    try:
        slots = await slot_service.get_vendor_slots(
            vendor_id=current_vendor.id,
            slot_date=slot_date
        )
        
        return DeliverySlotListResponse(
            items=[DeliverySlotResponse.model_validate(slot) for slot in slots],
            total=len(slots)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching delivery slots: {str(e)}",
        )


@router.post("/vendors/me/delivery-slots/bulk", response_model=dict)
async def bulk_create_delivery_slots(
    config: dict,
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Bulk create recurring delivery slots.
    
    - **start_date**: Start date (required)
    - **end_date**: End date (required)
    - **days_of_week**: List of days [0-6], 0=Monday (optional, default all days)
    - **start_time**: Start time (required)
    - **end_time**: End time (required)
    - **max_orders**: Max orders per slot (optional, default 10)
    - **slot_duration_minutes**: Duration of each slot in minutes (optional, default 60)
    """
    slot_service = DeliverySlotService(db)
    
    try:
        slots = await slot_service.create_recurring_slots(
            vendor_id=current_vendor.id,
            config=config
        )
        await db.commit()
        
        return {
            "message": f"Created {len(slots)} delivery slots",
            "created_count": len(slots),
            "slots": [
                {
                    "id": str(slot.id),
                    "slot_date": slot.slot_date.isoformat(),
                    "start_time": slot.start_time.isoformat(),
                    "end_time": slot.end_time.isoformat(),
                    "max_orders": slot.max_orders,
                }
                for slot in slots
            ]
        }
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.put("/vendors/me/delivery-slots/{slot_id}", response_model=DeliverySlotResponse)
async def update_delivery_slot(
    slot_id: UUID,
    update_data: DeliverySlotUpdate,
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update a delivery slot.
    
    - **max_orders**: Maximum orders (optional)
    - **is_available**: Availability status (optional)
    """
    slot_service = DeliverySlotService(db)
    
    # Verify slot belongs to this vendor
    slot = await slot_service._get_slot_by_id(slot_id)
    if not slot or slot.vendor_id != current_vendor.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery slot not found",
        )
    
    try:
        updated_slot = await slot_service.update_slot(
            slot_id=slot_id,
            update_data=update_data.model_dump(exclude_unset=True)
        )
        await db.commit()
        
        return DeliverySlotResponse.model_validate(updated_slot)
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete("/vendors/me/delivery-slots/{slot_id}", response_model=MessageResponse)
async def delete_delivery_slot(
    slot_id: UUID,
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Delete a delivery slot.
    """
    slot_service = DeliverySlotService(db)
    
    # Verify slot belongs to this vendor
    slot = await slot_service._get_slot_by_id(slot_id)
    if not slot or slot.vendor_id != current_vendor.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery slot not found",
        )
    
    try:
        await slot_service.delete_slot(slot_id)
        await db.commit()
        
        return MessageResponse(message="Delivery slot deleted successfully")
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/vendors/me/delivery-slots/capacity", response_model=dict)
async def get_capacity_summary(
    target_date: Optional[date] = Query(None, description="Date to check capacity (default: today)"),
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get capacity summary for delivery slots.
    """
    slot_service = DeliverySlotService(db)
    
    try:
        summary = await slot_service.get_vendor_capacity_summary(
            vendor_id=current_vendor.id,
            target_date=target_date
        )
        return summary
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching capacity summary: {str(e)}",
        )
