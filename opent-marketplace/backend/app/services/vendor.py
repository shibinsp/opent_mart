"""
Vendor service for business logic.
"""
import math
from decimal import Decimal
from typing import Optional, List, Dict, Any
from uuid import UUID

from sqlalchemy import select, and_, or_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.vendor import Vendor, VendorStatus, KYCStatus
from app.models.user import User, UserRole
from app.schemas.vendor import VendorCreate, VendorUpdate


class VendorService:
    """Service class for vendor-related operations."""
    
    # Earth's radius in kilometers for distance calculation
    EARTH_RADIUS_KM = 6371.0
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_vendor(self, user_id: UUID, vendor_data: VendorCreate) -> Vendor:
        """
        Register a new vendor.
        
        Args:
            user_id: ID of the user creating the vendor profile
            vendor_data: Vendor registration data
            
        Returns:
            Newly created vendor
            
        Raises:
            ValueError: If user already has a vendor profile
        """
        # Check if user already has a vendor profile
        existing_vendor = await self.get_vendor_by_user_id(user_id)
        if existing_vendor:
            raise ValueError("User already has a vendor profile")
        
        # Create vendor object
        db_vendor = Vendor(
            user_id=user_id,
            business_name=vendor_data.business_name,
            business_type=vendor_data.business_type,
            description=vendor_data.description,
            shop_image_url=vendor_data.shop_image_url,
            latitude=vendor_data.latitude,
            longitude=vendor_data.longitude,
            address=vendor_data.address,
            pincode=vendor_data.pincode,
            delivery_radius_km=vendor_data.delivery_radius_km or Decimal("3.00"),
            max_orders_per_slot=vendor_data.max_orders_per_slot or 10,
            commission_rate=vendor_data.commission_rate or Decimal("10.00"),
            status=VendorStatus.PENDING,
            kyc_status=KYCStatus.PENDING,
            is_online=False,
        )
        
        self.db.add(db_vendor)
        await self.db.flush()
        await self.db.refresh(db_vendor)
        
        # Update user role to vendor
        user_result = await self.db.execute(select(User).where(User.id == user_id))
        user = user_result.scalar_one_or_none()
        if user and user.role != UserRole.VENDOR:
            user.role = UserRole.VENDOR
            self.db.add(user)
            await self.db.flush()
        
        return db_vendor
    
    async def get_vendor_by_id(self, vendor_id: UUID) -> Optional[Vendor]:
        """
        Get vendor by ID.
        
        Args:
            vendor_id: Vendor UUID
            
        Returns:
            Vendor object or None
        """
        result = await self.db.execute(select(Vendor).where(Vendor.id == vendor_id))
        return result.scalar_one_or_none()
    
    async def get_vendor_by_user_id(self, user_id: UUID) -> Optional[Vendor]:
        """
        Get vendor by user ID.
        
        Args:
            user_id: User UUID
            
        Returns:
            Vendor object or None
        """
        result = await self.db.execute(select(Vendor).where(Vendor.user_id == user_id))
        return result.scalar_one_or_none()
    
    async def update_vendor(self, vendor_id: UUID, update_data: VendorUpdate) -> Vendor:
        """
        Update vendor information.
        
        Args:
            vendor_id: Vendor UUID
            update_data: Data to update
            
        Returns:
            Updated vendor
            
        Raises:
            ValueError: If vendor not found
        """
        vendor = await self.get_vendor_by_id(vendor_id)
        if not vendor:
            raise ValueError("Vendor not found")
        
        update_dict = update_data.model_dump(exclude_unset=True)
        
        for field, value in update_dict.items():
            if field not in ["categories", "schedule"] and value is not None:
                setattr(vendor, field, value)
        
        self.db.add(vendor)
        await self.db.flush()
        await self.db.refresh(vendor)
        
        return vendor
    
    async def update_vendor_status(
        self, 
        vendor_id: UUID, 
        status: VendorStatus,
        reason: Optional[str] = None
    ) -> Vendor:
        """
        Update vendor approval status (admin only).
        
        Args:
            vendor_id: Vendor UUID
            status: New status (pending, approved, suspended, rejected)
            reason: Optional reason for status change
            
        Returns:
            Updated vendor
            
        Raises:
            ValueError: If vendor not found
        """
        vendor = await self.get_vendor_by_id(vendor_id)
        if not vendor:
            raise ValueError("Vendor not found")
        
        vendor.status = status
        self.db.add(vendor)
        await self.db.flush()
        await self.db.refresh(vendor)
        
        return vendor
    
    async def update_kyc_status(
        self, 
        vendor_id: UUID, 
        kyc_status: KYCStatus,
        rejection_reason: Optional[str] = None
    ) -> Vendor:
        """
        Update vendor KYC verification status.
        
        Args:
            vendor_id: Vendor UUID
            kyc_status: New KYC status
            rejection_reason: Optional rejection reason
            
        Returns:
            Updated vendor
            
        Raises:
            ValueError: If vendor not found
        """
        vendor = await self.get_vendor_by_id(vendor_id)
        if not vendor:
            raise ValueError("Vendor not found")
        
        vendor.kyc_status = kyc_status
        self.db.add(vendor)
        await self.db.flush()
        await self.db.refresh(vendor)
        
        return vendor
    
    async def update_location(
        self,
        vendor_id: UUID,
        lat: Decimal,
        lng: Decimal,
        address: str,
        pincode: Optional[str] = None
    ) -> Vendor:
        """
        Update vendor shop location.
        
        Args:
            vendor_id: Vendor UUID
            lat: Latitude
            lng: Longitude
            address: Full address
            pincode: Optional pincode
            
        Returns:
            Updated vendor
            
        Raises:
            ValueError: If vendor not found
        """
        vendor = await self.get_vendor_by_id(vendor_id)
        if not vendor:
            raise ValueError("Vendor not found")
        
        vendor.latitude = lat
        vendor.longitude = lng
        vendor.address = address
        if pincode:
            vendor.pincode = pincode
        
        self.db.add(vendor)
        await self.db.flush()
        await self.db.refresh(vendor)
        
        return vendor
    
    async def update_delivery_config(
        self,
        vendor_id: UUID,
        radius: Decimal,
        max_orders: int
    ) -> Vendor:
        """
        Update vendor delivery settings.
        
        Args:
            vendor_id: Vendor UUID
            radius: Delivery radius in km (0.5 to 10)
            max_orders: Max orders per slot (1 to 100)
            
        Returns:
            Updated vendor
            
        Raises:
            ValueError: If vendor not found or invalid values
        """
        if radius < Decimal("0.5") or radius > Decimal("10.0"):
            raise ValueError("Delivery radius must be between 0.5 and 10 km")
        
        if max_orders < 1 or max_orders > 100:
            raise ValueError("Max orders per slot must be between 1 and 100")
        
        vendor = await self.get_vendor_by_id(vendor_id)
        if not vendor:
            raise ValueError("Vendor not found")
        
        vendor.delivery_radius_km = radius
        vendor.max_orders_per_slot = max_orders
        
        self.db.add(vendor)
        await self.db.flush()
        await self.db.refresh(vendor)
        
        return vendor
    
    async def toggle_online_status(self, vendor_id: UUID) -> Vendor:
        """
        Toggle vendor online/offline status.
        
        Args:
            vendor_id: Vendor UUID
            
        Returns:
            Updated vendor
            
        Raises:
            ValueError: If vendor not found
        """
        vendor = await self.get_vendor_by_id(vendor_id)
        if not vendor:
            raise ValueError("Vendor not found")
        
        vendor.is_online = not vendor.is_online
        
        self.db.add(vendor)
        await self.db.flush()
        await self.db.refresh(vendor)
        
        return vendor
    
    async def set_online_status(self, vendor_id: UUID, is_online: bool) -> Vendor:
        """
        Set vendor online/offline status explicitly.
        
        Args:
            vendor_id: Vendor UUID
            is_online: New online status
            
        Returns:
            Updated vendor
            
        Raises:
            ValueError: If vendor not found
        """
        vendor = await self.get_vendor_by_id(vendor_id)
        if not vendor:
            raise ValueError("Vendor not found")
        
        vendor.is_online = is_online
        
        self.db.add(vendor)
        await self.db.flush()
        await self.db.refresh(vendor)
        
        return vendor
    
    @staticmethod
    def calculate_distance(
        vendor_lat: Decimal,
        vendor_lng: Decimal,
        customer_lat: Decimal,
        customer_lng: Decimal
    ) -> Decimal:
        """
        Calculate distance between two coordinates using Haversine formula.
        
        Args:
            vendor_lat: Vendor latitude
            vendor_lng: Vendor longitude
            customer_lat: Customer latitude
            customer_lng: Customer longitude
            
        Returns:
            Distance in kilometers
        """
        # Convert to radians
        lat1 = math.radians(float(vendor_lat))
        lon1 = math.radians(float(vendor_lng))
        lat2 = math.radians(float(customer_lat))
        lon2 = math.radians(float(customer_lng))
        
        # Haversine formula
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        distance = VendorService.EARTH_RADIUS_KM * c
        return Decimal(str(round(distance, 2)))
    
    async def get_nearby_vendors(
        self,
        lat: Decimal,
        lng: Decimal,
        radius: Decimal = Decimal("5.0"),
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Find vendors near a location.
        
        Args:
            lat: Customer latitude
            lng: Customer longitude
            radius: Search radius in km
            limit: Maximum results
            
        Returns:
            List of vendors with distance information
        """
        # Get all approved and online vendors
        result = await self.db.execute(
            select(Vendor).where(
                and_(
                    Vendor.status == VendorStatus.APPROVED,
                    Vendor.is_online == True
                )
            )
        )
        vendors = result.scalars().all()
        
        # Calculate distance for each vendor and filter
        nearby_vendors = []
        for vendor in vendors:
            distance = self.calculate_distance(
                vendor.latitude, vendor.longitude, lat, lng
            )
            if distance <= radius:
                nearby_vendors.append({
                    "vendor": vendor,
                    "distance_km": distance
                })
        
        # Sort by distance
        nearby_vendors.sort(key=lambda x: x["distance_km"])
        
        return nearby_vendors[:limit]
    
    async def search_vendors(
        self,
        lat: Decimal,
        lng: Decimal,
        radius: Decimal = Decimal("5.0"),
        filters: Optional[Dict[str, Any]] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """
        Search vendors with filters and geo-location.
        
        Args:
            lat: Customer latitude
            lng: Customer longitude
            radius: Search radius in km
            filters: Optional filters (business_type, min_rating, query, is_open)
            page: Page number
            page_size: Items per page
            
        Returns:
            Paginated list of vendors with distance
        """
        filters = filters or {}
        
        # Build base query
        query = select(Vendor).where(Vendor.status == VendorStatus.APPROVED)
        
        # Apply filters
        if filters.get("business_type"):
            query = query.where(Vendor.business_type == filters["business_type"])
        
        if filters.get("is_open") is not None:
            query = query.where(Vendor.is_online == filters["is_open"])
        
        if filters.get("min_rating"):
            query = query.where(Vendor.avg_rating >= filters["min_rating"])
        
        if filters.get("query"):
            search_term = f"%{filters['query']}%"
            query = query.where(
                or_(
                    Vendor.business_name.ilike(search_term),
                    Vendor.description.ilike(search_term)
                )
            )
        
        # Execute query
        result = await self.db.execute(query)
        vendors = result.scalars().all()
        
        # Calculate distances and filter by radius
        vendors_with_distance = []
        for vendor in vendors:
            distance = self.calculate_distance(
                vendor.latitude, vendor.longitude, lat, lng
            )
            if distance <= radius:
                vendors_with_distance.append({
                    "vendor": vendor,
                    "distance_km": distance
                })
        
        # Sort by distance
        vendors_with_distance.sort(key=lambda x: x["distance_km"])
        
        # Pagination
        total = len(vendors_with_distance)
        start = (page - 1) * page_size
        end = start + page_size
        paginated = vendors_with_distance[start:end]
        
        return {
            "items": paginated,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size
        }
    
    async def update_rating(self, vendor_id: UUID) -> Vendor:
        """
        Recalculate vendor average rating from reviews.
        
        Args:
            vendor_id: Vendor UUID
            
        Returns:
            Updated vendor
        """
        from app.models.review import Review
        
        result = await self.db.execute(
            select(func.avg(Review.rating), func.count(Review.id))
            .where(Review.vendor_id == vendor_id)
        )
        avg_rating, total_reviews = result.one_or_none() or (0, 0)
        
        vendor = await self.get_vendor_by_id(vendor_id)
        if vendor:
            vendor.avg_rating = Decimal(str(avg_rating or 0))
            vendor.total_reviews = total_reviews or 0
            self.db.add(vendor)
            await self.db.flush()
            await self.db.refresh(vendor)
        
        return vendor
