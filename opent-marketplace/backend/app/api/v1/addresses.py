"""
Address API endpoints for Opent hyperlocal marketplace.

Handles address management:
- List user addresses
- Create new address
- Get/update/delete address
- Set default address
"""

import uuid
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, get_current_user
from app.models.user import User
from app.schemas.address import (
    AddressCreate,
    AddressUpdate,
    AddressResponse,
    AddressListResponse,
    DeliveryRadiusCheckRequest,
    DeliveryRadiusCheckResponse,
)
from app.schemas.common import MessageResponse
from app.services.address import AddressService

router = APIRouter()


@router.get("/users/me/addresses", response_model=AddressListResponse)
async def list_addresses(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get all addresses for the current user.
    
    Returns addresses sorted by default first, then by creation date.
    """
    address_service = AddressService(db)
    addresses = await address_service.get_user_addresses(current_user.id)
    
    address_responses = []
    for addr in addresses:
        address_responses.append(
            AddressResponse(
                id=addr.id,
                user_id=addr.user_id,
                label=addr.label,
                address_line1=addr.address_line1,
                address_line2=addr.address_line2,
                landmark=addr.landmark,
                city=addr.city,
                state=addr.state,
                pincode=addr.pincode,
                latitude=addr.latitude,
                longitude=addr.longitude,
                is_default=addr.is_default,
                contact_name=addr.recipient_name,
                contact_phone=addr.phone,
                delivery_instructions=None,  # Not in model
                created_at=addr.created_at,
                updated_at=addr.updated_at,
                full_address=addr.to_dict(),
            )
        )
    
    return AddressListResponse(
        items=address_responses,
        total=len(address_responses),
    )


@router.post("/users/me/addresses", response_model=AddressResponse, status_code=status.HTTP_201_CREATED)
async def create_address(
    address_data: AddressCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Create a new address for the current user.
    
    - **label**: Address label (e.g., "Home", "Office")
    - **address_line1**: Street address
    - **address_line2**: Apartment, suite, etc. (optional)
    - **landmark**: Nearby landmark (optional)
    - **city**: City name
    - **state**: State name
    - **pincode**: Postal code
    - **latitude**: GPS latitude (optional)
    - **longitude**: GPS longitude (optional)
    - **is_default**: Set as default address
    - **contact_name**: Recipient name (optional, defaults to user name)
    - **contact_phone**: Contact phone (optional, defaults to user phone)
    """
    address_service = AddressService(db)
    
    try:
        address = await address_service.create_address(
            user_id=current_user.id,
            address_data=address_data,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    
    return AddressResponse(
        id=address.id,
        user_id=address.user_id,
        label=address.label,
        address_line1=address.address_line1,
        address_line2=address.address_line2,
        landmark=address.landmark,
        city=address.city,
        state=address.state,
        pincode=address.pincode,
        latitude=address.latitude,
        longitude=address.longitude,
        is_default=address.is_default,
        contact_name=address.recipient_name,
        contact_phone=address.phone,
        delivery_instructions=None,
        created_at=address.created_at,
        updated_at=address.updated_at,
        full_address=address.to_dict(),
    )


@router.get("/users/me/addresses/{address_id}", response_model=AddressResponse)
async def get_address(
    address_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get a specific address by ID.
    
    - **address_id**: Address UUID
    """
    address_service = AddressService(db)
    address = await address_service.get_address_by_id(address_id, current_user.id)
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found",
        )
    
    return AddressResponse(
        id=address.id,
        user_id=address.user_id,
        label=address.label,
        address_line1=address.address_line1,
        address_line2=address.address_line2,
        landmark=address.landmark,
        city=address.city,
        state=address.state,
        pincode=address.pincode,
        latitude=address.latitude,
        longitude=address.longitude,
        is_default=address.is_default,
        contact_name=address.recipient_name,
        contact_phone=address.phone,
        delivery_instructions=None,
        created_at=address.created_at,
        updated_at=address.updated_at,
        full_address=address.to_dict(),
    )


@router.put("/users/me/addresses/{address_id}", response_model=AddressResponse)
async def update_address(
    address_id: uuid.UUID,
    address_data: AddressUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update an existing address.
    
    - **address_id**: Address UUID to update
    - All fields are optional - only provided fields will be updated
    """
    address_service = AddressService(db)
    
    try:
        address = await address_service.update_address(
            address_id=address_id,
            update_data=address_data,
            user_id=current_user.id,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    
    return AddressResponse(
        id=address.id,
        user_id=address.user_id,
        label=address.label,
        address_line1=address.address_line1,
        address_line2=address.address_line2,
        landmark=address.landmark,
        city=address.city,
        state=address.state,
        pincode=address.pincode,
        latitude=address.latitude,
        longitude=address.longitude,
        is_default=address.is_default,
        contact_name=address.recipient_name,
        contact_phone=address.phone,
        delivery_instructions=None,
        created_at=address.created_at,
        updated_at=address.updated_at,
        full_address=address.to_dict(),
    )


@router.delete("/users/me/addresses/{address_id}", response_model=MessageResponse)
async def delete_address(
    address_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Delete an address.
    
    - **address_id**: Address UUID to delete
    
    If the deleted address was the default, another address will be set as default.
    """
    address_service = AddressService(db)
    
    try:
        await address_service.delete_address(address_id, current_user.id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    
    return MessageResponse(message="Address deleted successfully")


@router.patch("/users/me/addresses/{address_id}/default", response_model=AddressResponse)
async def set_default_address(
    address_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Set an address as the default for the current user.
    
    - **address_id**: Address UUID to set as default
    """
    address_service = AddressService(db)
    
    try:
        address = await address_service.set_default_address(
            user_id=current_user.id,
            address_id=address_id,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    
    return AddressResponse(
        id=address.id,
        user_id=address.user_id,
        label=address.label,
        address_line1=address.address_line1,
        address_line2=address.address_line2,
        landmark=address.landmark,
        city=address.city,
        state=address.state,
        pincode=address.pincode,
        latitude=address.latitude,
        longitude=address.longitude,
        is_default=address.is_default,
        contact_name=address.recipient_name,
        contact_phone=address.phone,
        delivery_instructions=None,
        created_at=address.created_at,
        updated_at=address.updated_at,
        full_address=address.to_dict(),
    )


@router.post("/addresses/check-delivery-radius", response_model=DeliveryRadiusCheckResponse)
async def check_delivery_radius(
    check_data: DeliveryRadiusCheckRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Check if an address is within a vendor's delivery radius.
    
    - **vendor_id**: Vendor UUID to check against
    - **address_id**: Address UUID to check
    
    Returns:
    - **is_within_radius**: Whether address is deliverable
    - **distance_km**: Distance from vendor to address
    - **max_radius_km**: Vendor's maximum delivery radius
    - **vendor_name**: Vendor's business name
    """
    address_service = AddressService(db)
    
    try:
        result = await address_service.check_vendor_delivery_radius(
            vendor_id=check_data.vendor_id,
            address_id=check_data.address_id,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    
    return result


@router.get("/users/me/addresses/search", response_model=AddressListResponse)
async def search_addresses(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Search user's addresses by label, city, or pincode.
    
    - **q**: Search query string
    - **limit**: Maximum number of results (default: 10, max: 50)
    """
    address_service = AddressService(db)
    addresses = await address_service.search_addresses(
        user_id=current_user.id,
        query=q,
        limit=limit,
    )
    
    address_responses = []
    for addr in addresses:
        address_responses.append(
            AddressResponse(
                id=addr.id,
                user_id=addr.user_id,
                label=addr.label,
                address_line1=addr.address_line1,
                address_line2=addr.address_line2,
                landmark=addr.landmark,
                city=addr.city,
                state=addr.state,
                pincode=addr.pincode,
                latitude=addr.latitude,
                longitude=addr.longitude,
                is_default=addr.is_default,
                contact_name=addr.recipient_name,
                contact_phone=addr.phone,
                delivery_instructions=None,
                created_at=addr.created_at,
                updated_at=addr.updated_at,
                full_address=addr.to_dict(),
            )
        )
    
    return AddressListResponse(
        items=address_responses,
        total=len(address_responses),
    )
