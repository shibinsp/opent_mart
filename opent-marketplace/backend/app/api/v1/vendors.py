"""
Vendor management endpoints.
"""
from decimal import Decimal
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
from app.models.vendor import Vendor, VendorStatus
from app.schemas.vendor import (
    VendorCreate,
    VendorUpdate,
    VendorResponse,
    VendorListResponse,
    VendorDeliveryConfigUpdate,
    VendorOnlineStatusUpdate,
    VendorSearchParams,
)
from app.schemas.common import MessageResponse
from app.services.vendor import VendorService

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
    
    vendor_service = VendorService(db)
    vendor = await vendor_service.get_vendor_by_user_id(current_user.id)
    
    if not vendor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor profile not found",
        )
    
    return vendor


@router.post("/register", response_model=VendorResponse, status_code=status.HTTP_201_CREATED)
async def register_vendor(
    vendor_data: VendorCreate,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Register a new vendor (authenticated users only).
    
    - **business_name**: Shop/business name (required)
    - **business_type**: Type of business - grocery, dairy, bakery, pharmacy, general (required)
    - **description**: Shop description (optional)
    - **latitude**: Shop latitude (required)
    - **longitude**: Shop longitude (required)
    - **address**: Complete shop address (required)
    - **pincode**: Area pincode (required)
    """
    vendor_service = VendorService(db)
    
    # Check if user already has a vendor profile
    existing = await vendor_service.get_vendor_by_user_id(current_user.id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already has a vendor profile",
        )
    
    try:
        vendor = await vendor_service.create_vendor(
            user_id=current_user.id,
            vendor_data=vendor_data
        )
        await db.commit()
        return vendor
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/me", response_model=VendorResponse)
async def get_my_vendor_profile(
    current_vendor: Vendor = Depends(get_current_vendor),
):
    """Get current vendor's profile."""
    return current_vendor


@router.put("/me", response_model=VendorResponse)
async def update_my_vendor_profile(
    update_data: VendorUpdate,
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update current vendor's profile.
    
    - **business_name**: Shop/business name (optional)
    - **business_type**: Type of business (optional)
    - **description**: Shop description (optional)
    - **shop_image_url**: Shop photo URL (optional)
    - **address**: Complete shop address (optional)
    - **pincode**: Area pincode (optional)
    """
    vendor_service = VendorService(db)
    
    try:
        updated_vendor = await vendor_service.update_vendor(
            vendor_id=current_vendor.id,
            update_data=update_data
        )
        await db.commit()
        return updated_vendor
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.put("/me/location", response_model=VendorResponse)
async def update_my_location(
    lat: Decimal = Query(..., ge=-90, le=90, description="Shop latitude"),
    lng: Decimal = Query(..., ge=-180, le=180, description="Shop longitude"),
    address: str = Query(..., min_length=5, description="Complete shop address"),
    pincode: Optional[str] = Query(None, min_length=4, max_length=10, description="Area pincode"),
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update current vendor's shop location.
    
    - **lat**: Shop latitude (required)
    - **lng**: Shop longitude (required)
    - **address**: Complete shop address (required)
    - **pincode**: Area pincode (optional)
    """
    vendor_service = VendorService(db)
    
    try:
        updated_vendor = await vendor_service.update_location(
            vendor_id=current_vendor.id,
            lat=lat,
            lng=lng,
            address=address,
            pincode=pincode
        )
        await db.commit()
        return updated_vendor
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.put("/me/delivery-config", response_model=VendorResponse)
async def update_my_delivery_config(
    config: VendorDeliveryConfigUpdate,
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update current vendor's delivery configuration.
    
    - **delivery_radius_km**: Maximum delivery radius in km (0.5 to 10)
    - **max_orders_per_slot**: Maximum orders per delivery slot (1 to 100)
    """
    vendor_service = VendorService(db)
    
    try:
        updated_vendor = await vendor_service.update_delivery_config(
            vendor_id=current_vendor.id,
            radius=config.delivery_radius_km,
            max_orders=config.max_orders_per_slot
        )
        await db.commit()
        return updated_vendor
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.patch("/me/status", response_model=VendorResponse)
async def toggle_my_online_status(
    status_update: VendorOnlineStatusUpdate,
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Toggle current vendor's online/offline status.
    
    - **is_online**: true to go online, false to go offline
    """
    vendor_service = VendorService(db)
    
    try:
        updated_vendor = await vendor_service.set_online_status(
            vendor_id=current_vendor.id,
            is_online=status_update.is_online
        )
        await db.commit()
        return updated_vendor
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/nearby", response_model=VendorListResponse)
async def get_nearby_vendors(
    lat: Decimal = Query(..., ge=-90, le=90, description="Customer latitude"),
    lng: Decimal = Query(..., ge=-180, le=180, description="Customer longitude"),
    radius: Decimal = Query(default=Decimal("5.0"), ge=Decimal("0.5"), le=Decimal("50.0"), description="Search radius in km"),
    business_type: Optional[str] = Query(None, pattern=r"^(grocery|dairy|bakery|pharmacy|general)$", description="Filter by business type"),
    is_open: Optional[bool] = Query(None, description="Filter by online status"),
    min_rating: Optional[Decimal] = Query(None, ge=0, le=5, description="Minimum rating filter"),
    query: Optional[str] = Query(None, min_length=2, max_length=100, description="Search query"),
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Search for vendors near a location (public endpoint).
    
    - **lat**: Customer latitude (required)
    - **lng**: Customer longitude (required)
    - **radius**: Search radius in km (default: 5, max: 50)
    - **business_type**: Filter by business type (optional)
    - **is_open**: Filter by online status (optional)
    - **min_rating**: Minimum rating filter (optional)
    - **query**: Search by business name/description (optional)
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    """
    vendor_service = VendorService(db)
    
    filters = {
        "business_type": business_type,
        "is_open": is_open,
        "min_rating": min_rating,
        "query": query,
    }
    
    # Remove None values
    filters = {k: v for k, v in filters.items() if v is not None}
    
    try:
        result = await vendor_service.search_vendors(
            lat=lat,
            lng=lng,
            radius=radius,
            filters=filters,
            page=page,
            page_size=page_size
        )
        
        # Transform items for response
        items = []
        for item in result["items"]:
            vendor = item["vendor"]
            vendor_dict = {
                "id": vendor.id,
                "user_id": vendor.user_id,
                "business_name": vendor.business_name,
                "business_type": vendor.business_type,
                "description": vendor.description,
                "shop_image_url": vendor.shop_image_url,
                "latitude": vendor.latitude,
                "longitude": vendor.longitude,
                "address": vendor.address,
                "pincode": vendor.pincode,
                "delivery_radius_km": vendor.delivery_radius_km,
                "max_orders_per_slot": vendor.max_orders_per_slot,
                "commission_rate": vendor.commission_rate,
                "avg_rating": vendor.avg_rating,
                "total_reviews": vendor.total_reviews,
                "status": vendor.status.value,
                "kyc_status": vendor.kyc_status.value,
                "is_online": vendor.is_online,
                "created_at": vendor.created_at,
                "updated_at": vendor.updated_at,
                "distance_km": item["distance_km"],
            }
            items.append(vendor_dict)
        
        return {
            "items": items,
            "total": result["total"],
            "page": result["page"],
            "page_size": result["page_size"],
            "pages": result["pages"],
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching vendors: {str(e)}",
        )


@router.get("/{vendor_id}", response_model=VendorResponse)
async def get_vendor_by_id(
    vendor_id: UUID,
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get a vendor by ID (public endpoint).
    Only returns approved and active vendors.
    """
    vendor_service = VendorService(db)
    vendor = await vendor_service.get_vendor_by_id(vendor_id)
    
    if not vendor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor not found",
        )
    
    # Only show approved vendors publicly
    if vendor.status != VendorStatus.APPROVED:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor not found",
        )
    
    return vendor


# Admin endpoints

@router.patch("/{vendor_id}/status", response_model=VendorResponse)
async def update_vendor_status(
    vendor_id: UUID,
    status: VendorStatus,
    reason: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update vendor approval status (admin only).
    
    - **status**: pending, approved, suspended, or rejected
    - **reason**: Reason for status change (optional)
    """
    # Check admin role
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    
    vendor_service = VendorService(db)
    
    try:
        updated_vendor = await vendor_service.update_vendor_status(
            vendor_id=vendor_id,
            status=status,
            reason=reason
        )
        await db.commit()
        return updated_vendor
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.get("/admin/pending", response_model=VendorListResponse)
async def list_pending_vendors(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    List vendors awaiting approval (admin only).
    """
    # Check admin role
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    
    from sqlalchemy import select, func
    
    # Get total count
    count_result = await db.execute(
        select(func.count(Vendor.id)).where(Vendor.status == VendorStatus.PENDING)
    )
    total = count_result.scalar()
    
    # Get pending vendors
    result = await db.execute(
        select(Vendor)
        .where(Vendor.status == VendorStatus.PENDING)
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    vendors = result.scalars().all()
    
    return {
        "items": list(vendors),
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size,
    }
