"""
Address service for Opent hyperlocal marketplace.

Handles address management including:
- CRUD operations for user addresses
- Default address management
- Delivery radius calculations
"""

import uuid
from decimal import Decimal
from typing import Optional, List, Tuple
from math import radians, cos, sin, asin, sqrt

from sqlalchemy import select, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.address import Address
from app.models.vendor import Vendor
from app.schemas.address import (
    AddressCreate,
    AddressUpdate,
    AddressValidationResponse,
    DeliveryRadiusCheckResponse,
)


class AddressService:
    """Service for address operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_user_addresses(
        self,
        user_id: uuid.UUID,
        include_deleted: bool = False,
    ) -> List[Address]:
        """
        Get all addresses for a user.
        
        Args:
            user_id: User ID
            include_deleted: Whether to include soft-deleted addresses
            
        Returns:
            List of Address objects
        """
        query = select(Address).where(Address.user_id == user_id)
        
        # Order by default first, then by creation date
        query = query.order_by(desc(Address.is_default), desc(Address.created_at))
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_address_by_id(
        self,
        address_id: uuid.UUID,
        user_id: Optional[uuid.UUID] = None,
    ) -> Optional[Address]:
        """
        Get address by ID.
        
        Args:
            address_id: Address ID
            user_id: Optional user ID to verify ownership
            
        Returns:
            Address object or None
        """
        query = select(Address).where(Address.id == address_id)
        
        if user_id:
            query = query.where(Address.user_id == user_id)
        
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def create_address(
        self,
        user_id: uuid.UUID,
        address_data: AddressCreate,
    ) -> Address:
        """
        Create a new address for a user.
        
        Args:
            user_id: User ID
            address_data: Address creation data
            
        Returns:
            Created Address object
        """
        # If this is the first address or marked as default, handle default logic
        if address_data.is_default:
            # Unset existing default
            await self._unset_default_address(user_id)
        
        # Check if this is the first address for the user
        result = await self.db.execute(
            select(Address).where(Address.user_id == user_id)
        )
        existing_addresses = result.scalars().all()
        
        is_default = address_data.is_default or len(existing_addresses) == 0
        
        # Create address
        address = Address(
            user_id=user_id,
            label=address_data.label,
            recipient_name=address_data.contact_name or address_data.recipient_name,
            phone=address_data.contact_phone or address_data.phone,
            address_line1=address_data.address_line1,
            address_line2=address_data.address_line2,
            landmark=address_data.landmark,
            city=address_data.city,
            state=address_data.state,
            pincode=address_data.pincode,
            latitude=address_data.latitude,
            longitude=address_data.longitude,
            is_default=is_default,
        )
        self.db.add(address)
        await self.db.flush()
        
        return address
    
    async def update_address(
        self,
        address_id: uuid.UUID,
        update_data: AddressUpdate,
        user_id: Optional[uuid.UUID] = None,
    ) -> Address:
        """
        Update an address.
        
        Args:
            address_id: Address ID
            update_data: Address update data
            user_id: Optional user ID to verify ownership
            
        Returns:
            Updated Address object
            
        Raises:
            ValueError: If address not found or not authorized
        """
        address = await self.get_address_by_id(address_id, user_id)
        
        if not address:
            raise ValueError("Address not found")
        
        # Handle default address change
        if update_data.is_default is True and not address.is_default:
            await self._unset_default_address(address.user_id)
            address.is_default = True
        elif update_data.is_default is False:
            address.is_default = False
        
        # Update fields
        update_dict = update_data.model_dump(exclude_unset=True, exclude={'is_default'})
        
        # Map field names
        field_mapping = {
            'contact_name': 'recipient_name',
            'contact_phone': 'phone',
        }
        
        for key, value in update_dict.items():
            # Map schema field names to model field names
            model_key = field_mapping.get(key, key)
            if hasattr(address, model_key):
                setattr(address, model_key, value)
        
        await self.db.flush()
        return address
    
    async def delete_address(
        self,
        address_id: uuid.UUID,
        user_id: Optional[uuid.UUID] = None,
    ) -> bool:
        """
        Delete an address.
        
        Args:
            address_id: Address ID
            user_id: Optional user ID to verify ownership
            
        Returns:
            True if deleted successfully
            
        Raises:
            ValueError: If address not found or not authorized
        """
        address = await self.get_address_by_id(address_id, user_id)
        
        if not address:
            raise ValueError("Address not found")
        
        was_default = address.is_default
        user_id = address.user_id
        
        await self.db.delete(address)
        await self.db.flush()
        
        # If deleted address was default, set another as default
        if was_default:
            await self._set_new_default(user_id)
        
        return True
    
    async def set_default_address(
        self,
        user_id: uuid.UUID,
        address_id: uuid.UUID,
    ) -> Address:
        """
        Set an address as the default for a user.
        
        Args:
            user_id: User ID
            address_id: Address ID to set as default
            
        Returns:
            Updated Address object
            
        Raises:
            ValueError: If address not found or not owned by user
        """
        address = await self.get_address_by_id(address_id, user_id)
        
        if not address:
            raise ValueError("Address not found")
        
        if address.user_id != user_id:
            raise ValueError("Address does not belong to user")
        
        # Unset current default
        await self._unset_default_address(user_id)
        
        # Set new default
        address.is_default = True
        await self.db.flush()
        
        return address
    
    async def get_default_address(self, user_id: uuid.UUID) -> Optional[Address]:
        """
        Get the default address for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            Default Address object or None
        """
        result = await self.db.execute(
            select(Address)
            .where(
                and_(
                    Address.user_id == user_id,
                    Address.is_default == True,
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def validate_address(
        self,
        address_line1: str,
        city: str,
        pincode: str,
    ) -> AddressValidationResponse:
        """
        Validate an address.
        
        Args:
            address_line1: Street address
            city: City name
            pincode: Postal code
            
        Returns:
            AddressValidationResponse
        """
        warnings = []
        is_valid = True
        
        # Basic validation
        if len(address_line1) < 5:
            warnings.append("Address line seems too short")
            is_valid = False
        
        if len(city) < 2:
            warnings.append("City name seems too short")
            is_valid = False
        
        if len(pincode) < 4:
            warnings.append("PIN code seems invalid")
            is_valid = False
        
        # TODO: Integrate with address validation API (e.g., Google Maps, India Post)
        # For now, return basic validation
        
        return AddressValidationResponse(
            is_valid=is_valid,
            normalized_address=f"{address_line1}, {city} - {pincode}" if is_valid else None,
            suggested_lat=None,
            suggested_lng=None,
            warnings=warnings,
        )
    
    @staticmethod
    def check_delivery_radius(
        vendor_lat: float,
        vendor_lng: float,
        radius: float,
        address_lat: float,
        address_lng: float,
    ) -> Tuple[bool, float]:
        """
        Check if an address is within a vendor's delivery radius.
        
        Args:
            vendor_lat: Vendor latitude
            vendor_lng: Vendor longitude
            radius: Delivery radius in kilometers
            address_lat: Address latitude
            address_lng: Address longitude
            
        Returns:
            Tuple of (is_within_radius, distance_km)
        """
        distance = AddressService._calculate_distance(
            vendor_lat, vendor_lng, address_lat, address_lng
        )
        
        return distance <= radius, distance
    
    async def check_vendor_delivery_radius(
        self,
        vendor_id: uuid.UUID,
        address_id: uuid.UUID,
    ) -> DeliveryRadiusCheckResponse:
        """
        Check if an address is within a vendor's delivery radius.
        
        Args:
            vendor_id: Vendor ID
            address_id: Address ID
            
        Returns:
            DeliveryRadiusCheckResponse
        """
        # Get vendor
        result = await self.db.execute(
            select(Vendor).where(Vendor.id == vendor_id)
        )
        vendor = result.scalar_one_or_none()
        
        if not vendor:
            raise ValueError("Vendor not found")
        
        # Get address
        result = await self.db.execute(
            select(Address).where(Address.id == address_id)
        )
        address = result.scalar_one_or_none()
        
        if not address:
            raise ValueError("Address not found")
        
        if not address.latitude or not address.longitude:
            return DeliveryRadiusCheckResponse(
                is_within_radius=False,
                distance_km=Decimal("0"),
                max_radius_km=vendor.delivery_radius_km,
                vendor_name=vendor.business_name,
            )
        
        is_within, distance = self.check_delivery_radius(
            float(vendor.latitude),
            float(vendor.longitude),
            float(vendor.delivery_radius_km),
            float(address.latitude),
            float(address.longitude),
        )
        
        return DeliveryRadiusCheckResponse(
            is_within_radius=is_within,
            distance_km=Decimal(str(round(distance, 2))),
            max_radius_km=vendor.delivery_radius_km,
            vendor_name=vendor.business_name,
        )
    
    async def _unset_default_address(self, user_id: uuid.UUID) -> None:
        """
        Unset the default address for a user.
        
        Args:
            user_id: User ID
        """
        result = await self.db.execute(
            select(Address).where(
                and_(
                    Address.user_id == user_id,
                    Address.is_default == True,
                )
            )
        )
        default_address = result.scalar_one_or_none()
        
        if default_address:
            default_address.is_default = False
            await self.db.flush()
    
    async def _set_new_default(self, user_id: uuid.UUID) -> None:
        """
        Set a new default address for a user if one exists.
        
        Args:
            user_id: User ID
        """
        result = await self.db.execute(
            select(Address)
            .where(Address.user_id == user_id)
            .order_by(desc(Address.created_at))
            .limit(1)
        )
        address = result.scalar_one_or_none()
        
        if address:
            address.is_default = True
            await self.db.flush()
    
    @staticmethod
    def _calculate_distance(
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float,
    ) -> float:
        """
        Calculate the great circle distance between two points on Earth.
        
        Args:
            lat1: Latitude of point 1
            lon1: Longitude of point 1
            lat2: Latitude of point 2
            lon2: Longitude of point 2
            
        Returns:
            Distance in kilometers
        """
        # Convert decimal degrees to radians
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        
        # Haversine formula
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
        c = 2 * asin(sqrt(a))
        
        # Radius of Earth in kilometers
        r = 6371
        
        return c * r
    
    async def search_addresses(
        self,
        user_id: uuid.UUID,
        query: str,
        limit: int = 10,
    ) -> List[Address]:
        """
        Search user's addresses by label, city, or pincode.
        
        Args:
            user_id: User ID
            query: Search query
            limit: Maximum results
            
        Returns:
            List of matching Address objects
        """
        search_pattern = f"%{query}%"
        
        result = await self.db.execute(
            select(Address)
            .where(
                and_(
                    Address.user_id == user_id,
                    or_(
                        Address.label.ilike(search_pattern),
                        Address.city.ilike(search_pattern),
                        Address.pincode.ilike(search_pattern),
                        Address.address_line1.ilike(search_pattern),
                    ),
                )
            )
            .order_by(desc(Address.is_default), desc(Address.created_at))
            .limit(limit)
        )
        
        return list(result.scalars().all())
