"""
KYC (Know Your Customer) document schemas for Opent hyperlocal marketplace.
"""
from datetime import date, datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class KYCDocumentType:
    """KYC document type constants."""
    SHOP_LICENSE = "shop_license"
    AADHAAR = "aadhaar"
    PAN = "pan"
    FSSAI = "fssai"  # Food Safety and Standards Authority of India
    GST = "gst"
    BANK_STATEMENT = "bank_statement"
    UTILITY_BILL = "utility_bill"
    RENT_AGREEMENT = "rent_agreement"
    OWNER_ID_PROOF = "owner_id_proof"


class KYCDocumentStatus:
    """KYC document status constants."""
    PENDING = "pending"
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    VERIFIED = "verified"
    REJECTED = "rejected"


class KYCDocumentBase(BaseModel):
    """Base schema with common KYC document fields."""
    document_type: str = Field(..., pattern=r"^(shop_license|aadhaar|pan|fssai|gst|bank_statement|utility_bill|rent_agreement|owner_id_proof)$")
    document_number: Optional[str] = Field(None, max_length=100, description="Document identification number")
    document_url: str = Field(..., max_length=500, description="URL to the uploaded document")
    expiry_date: Optional[date] = None
    notes: Optional[str] = Field(None, max_length=500)

    @field_validator("expiry_date")
    @classmethod
    def validate_expiry_date(cls, v: Optional[date]) -> Optional[date]:
        """Ensure expiry date is in the future if provided."""
        if v is not None and v <= date.today():
            raise ValueError("expiry_date must be in the future")
        return v


class KYCDocumentCreate(KYCDocumentBase):
    """Schema for creating a KYC document."""
    vendor_id: UUID


class KYCDocumentUpdate(BaseModel):
    """Schema for updating a KYC document."""
    document_number: Optional[str] = Field(None, max_length=100)
    document_url: Optional[str] = Field(None, max_length=500)
    expiry_date: Optional[date] = None
    notes: Optional[str] = Field(None, max_length=500)


class KYCDocumentReview(BaseModel):
    """Schema for admin reviewing a KYC document."""
    status: str = Field(..., pattern=r"^(verified|rejected)$")
    rejection_reason: Optional[str] = Field(None, max_length=500)
    reviewed_by: UUID

    @field_validator("rejection_reason")
    @classmethod
    def validate_rejection_reason(cls, v: Optional[str], info) -> Optional[str]:
        """Ensure rejection reason is provided if status is rejected."""
        status = info.data.get("status")
        if status == "rejected" and not v:
            raise ValueError("rejection_reason is required when status is 'rejected'")
        return v


class KYCDocumentInDB(KYCDocumentBase):
    """Schema for KYC document as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    vendor_id: UUID
    status: str = Field(default="submitted", pattern=r"^(pending|submitted|under_review|verified|rejected)$")
    submitted_at: datetime
    reviewed_at: Optional[datetime] = None
    reviewed_by: Optional[UUID] = None
    rejection_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class KYCDocumentResponse(KYCDocumentInDB):
    """Schema for KYC document API response."""
    document_type_display: Optional[str] = None
    is_expired: bool = False
    days_until_expiry: Optional[int] = None


class KYCDocumentListResponse(BaseModel):
    """Schema for paginated KYC document list response."""
    model_config = ConfigDict(from_attributes=True)

    items: List[KYCDocumentResponse]
    total: int
    page: int
    page_size: int
    pages: int


class KYCSubmissionRequest(BaseModel):
    """Schema for vendor submitting KYC documents."""
    vendor_id: UUID
    documents: List[KYCDocumentCreate] = Field(..., min_length=1)
    business_type: str = Field(..., pattern=r"^(grocery|dairy|bakery|pharmacy|general)$")


class KYCSubmissionResponse(BaseModel):
    """Schema for KYC submission response."""
    vendor_id: UUID
    submitted_documents: int
    required_documents: List[str]
    missing_documents: List[str]
    overall_status: str
    message: str


class KYCRequirementsResponse(BaseModel):
    """Schema for KYC requirements based on business type."""
    business_type: str
    required_documents: List[dict]  # [{type, name, description, is_mandatory}]
    optional_documents: List[dict]


class KYCStatusResponse(BaseModel):
    """Schema for vendor KYC status response."""
    model_config = ConfigDict(from_attributes=True)

    vendor_id: UUID
    overall_status: str = Field(..., pattern=r"^(pending|submitted|under_review|verified|rejected)$")
    documents: List[KYCDocumentResponse]
    verified_count: int
    pending_count: int
    rejected_count: int
    submitted_at: Optional[datetime] = None
    verified_at: Optional[datetime] = None
    can_resubmit: bool
    rejection_reason: Optional[str] = None


class KYCVerificationStats(BaseModel):
    """Schema for KYC verification statistics (admin)."""
    model_config = ConfigDict(from_attributes=True)

    total_submissions: int
    pending_review: int
    verified: int
    rejected: int
    avg_verification_time_hours: Optional[float] = None
    by_business_type: dict


class KYCFilterParams(BaseModel):
    """Schema for KYC filter parameters (admin)."""
    vendor_id: Optional[UUID] = None
    status: Optional[str] = Field(None, pattern=r"^(pending|submitted|under_review|verified|rejected)$")
    document_type: Optional[str] = Field(None, pattern=r"^(shop_license|aadhaar|pan|fssai|gst|bank_statement|utility_bill|rent_agreement|owner_id_proof)$")
    from_date: Optional[datetime] = None
    to_date: Optional[datetime] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class KYCBankDetails(BaseModel):
    """Schema for vendor bank details (part of KYC)."""
    account_holder_name: str = Field(..., min_length=2, max_length=100)
    account_number: str = Field(..., min_length=9, max_length=20)
    ifsc_code: str = Field(..., min_length=11, max_length=11, pattern=r"^[A-Z]{4}0[A-Z0-9]{6}$")
    bank_name: Optional[str] = Field(None, max_length=100)
    branch_name: Optional[str] = Field(None, max_length=100)
    is_verified: bool = False


class KYCBankDetailsUpdate(BaseModel):
    """Schema for updating vendor bank details."""
    account_holder_name: Optional[str] = Field(None, min_length=2, max_length=100)
    account_number: Optional[str] = Field(None, min_length=9, max_length=20)
    ifsc_code: Optional[str] = Field(None, min_length=11, max_length=11, pattern=r"^[A-Z]{4}0[A-Z0-9]{6}$")
    bank_name: Optional[str] = Field(None, max_length=100)
    branch_name: Optional[str] = Field(None, max_length=100)


class KYCBankVerificationResponse(BaseModel):
    """Schema for bank account verification response (penny drop)."""
    is_verified: bool
    account_holder_name: Optional[str] = None
    account_status: Optional[str] = None
    message: str
    verified_at: Optional[datetime] = None
