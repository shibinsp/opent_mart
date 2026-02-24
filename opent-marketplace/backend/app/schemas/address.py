"""
Address schemas for Opent hyperlocal marketplace.
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AddressBase(BaseModel):
    """Base schema with common address fields."""
    label: str = Field(..., min_length=1, max_length=50, description="e.g., 'Home', 'Office', 'Mom's House'")
    address_line1: str = Field(..., min_length=5, max_length=255, description="Street address")
    address_line2: Optional[str] = Field(None, max_length=255, description="Apartment, suite, unit, building, floor")
    landmark: Optional[str] = Field(None, max_length=100, description="Nearby landmark")
    city: str = Field(..., min_length=2, max_length=100)
    state: str = Field(..., min_length=2, max_length=100)
    pincode: str = Field(..., min_length=4, max_length=10)
    latitude: Optional[Decimal] = Field(None, ge=-90, le=90)
    longitude: Optional[Decimal] = Field(None, ge=-180, le=180)
    is_default: bool = False
    contact_name: Optional[str] = Field(None, min_length=2, max_length=100)
    contact_phone: Optional[str] = Field(None, max_length=15)
    delivery_instructions: Optional[str] = Field(None, max_length=200)


class AddressCreate(AddressBase):
    """Schema for creating a new address."""
    user_id: UUID


class AddressUpdate(BaseModel):
    """Schema for updating an address."""
    label: Optional[str] = Field(None, min_length=1, max_length=50)
    address_line1: Optional[str] = Field(None, min_length=5, max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    landmark: Optional[str] = Field(None, max_length=100)
    city: Optional[str] = Field(None, min_length=2, max_length=100)
    state: Optional[str] = Field(None, min_length=2, max_length=100)
    pincode: Optional[str] = Field(None, min_length=4, max_length=10)
    latitude: Optional[Decimal] = Field(None, ge=-90, le=90)
    longitude: Optional[Decimal] = Field(None, ge=-180, le=180)
    is_default: Optional[bool] = None
    contact_name: Optional[str] = Field(None, min_length=2, max_length=100)
    contact_phone: Optional[str] = Field(None, max_length=15)
    delivery_instructions: Optional[str] = Field(None, max_length=200)


class AddressInDB(AddressBase):
    """Schema for address as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime


class AddressResponse(AddressInDB):
    """Schema for address API response."""
    full_address: Optional[str] = None

    def model_post_init(self, __context):
        """Generate full address string."""
        parts = [self.address_line1]
        if self.address_line2:
            parts.append(self.address_line2)
        if self.landmark:
            parts.append(f"Near {self.landmark}")
        parts.append(f"{self.city}, {self.state}")
        parts.append(self.pincode)
        self.full_address = ", ".join(parts)


class AddressListResponse(BaseModel):
    """Schema for list of addresses response."""
    model_config = ConfigDict(from_attributes=True)

    items: list[AddressResponse]
    total: int


class AddressSnapshot(BaseModel):
    """Schema for address snapshot stored with order (denormalized)."""
    label: str
    address_line1: str
    address_line2: Optional[str] = None
    landmark: Optional[str] = None
    city: str
    state: str
    pincode: str
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    contact_name: Optional[str] = None
    contact_phone: Optional[str] = None
    delivery_instructions: Optional[str] = None

    def to_json(self) -> dict:
        """Convert to JSON-compatible dict for database storage."""
        return {
            "label": self.label,
            "address_line1": self.address_line1,
            "address_line2": self.address_line2,
            "landmark": self.landmark,
            "city": self.city,
            "state": self.state,
            "pincode": self.pincode,
            "latitude": str(self.latitude) if self.latitude else None,
            "longitude": str(self.longitude) if self.longitude else None,
            "contact_name": self.contact_name,
            "contact_phone": self.contact_phone,
            "delivery_instructions": self.delivery_instructions,
        }


class AddressValidationRequest(BaseModel):
    """Schema for address validation request."""
    address_line1: str = Field(..., min_length=5)
    city: str = Field(..., min_length=2)
    pincode: str = Field(..., min_length=4, max_length=10)


class AddressValidationResponse(BaseModel):
    """Schema for address validation response."""
    is_valid: bool
    normalized_address: Optional[str] = None
    suggested_lat: Optional[Decimal] = None
    suggested_lng: Optional[Decimal] = None
    warnings: list[str] = []


class DeliveryRadiusCheckRequest(BaseModel):
    """Schema for checking if address is within vendor delivery radius."""
    vendor_id: UUID
    address_id: UUID


class DeliveryRadiusCheckResponse(BaseModel):
    """Schema for delivery radius check response."""
    is_within_radius: bool
    distance_km: Decimal
    max_radius_km: Decimal
    vendor_name: str
