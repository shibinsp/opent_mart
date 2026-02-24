"""
KYCDocument Model

KYC documents uploaded by vendors for verification
"""

import uuid
from datetime import datetime
from enum import Enum as PyEnum
from typing import TYPE_CHECKING, Optional

from sqlalchemy import String, Text, Boolean, Integer, DateTime, ForeignKey, Index, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.vendor import Vendor


class DocumentType(str, PyEnum):
    """Types of KYC documents"""
    SHOP_LICENSE = "shop_license"
    AADHAAR = "aadhaar"
    PAN = "pan"
    FSSAI = "fssai"
    GST = "gst"
    BANK_STATEMENT = "bank_statement"
    OTHER = "other"


class KYCDocument(Base):
    """
    KYCDocument model - vendor verification documents
    
    Document Types:
        - shop_license: Business/shop registration
        - aadhaar: Identity proof
        - pan: Tax identification
        - fssai: Food safety license (for food vendors)
        - gst: GST registration
        - bank_statement: Bank account verification
        - other: Any other supporting document
    """
    __tablename__ = "kyc_documents"

    # Primary Key
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Document primary key"
    )

    # Foreign Keys
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Document owner (user)"
    )
    vendor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("vendors.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Associated vendor"
    )

    # Document Information
    document_type: Mapped[DocumentType] = mapped_column(
        SQLEnum(DocumentType, name="document_type"),
        nullable=False,
        index=True,
        comment="Type of KYC document"
    )
    document_number: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="Document number/identifier (masked)"
    )
    document_url: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        comment="Document file URL in S3/MinIO"
    )
    file_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Original file name"
    )
    file_size: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="File size in bytes"
    )
    mime_type: Mapped[str] = mapped_column(
        Boolean,
        nullable=False,
        comment="File MIME type - image/jpeg, image/png, application/pdf"
    )

    # Verification
    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Document verification status"
    )
    verified_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
        comment="Admin who verified the document"
    )
    verified_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Verification timestamp"
    )
    rejection_reason: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Reason if document was rejected"
    )
    notes: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Admin notes about the document"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        comment="Upload timestamp - UTC"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        comment="Last update timestamp - auto-update"
    )

    # Relationships
    user: Mapped["User"] = relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="kyc_documents"
    )
    vendor: Mapped["Vendor"] = relationship(
        "Vendor",
        back_populates="kyc_documents"
    )

    # Indexes
    __table_args__ = (
        Index("idx_kyc_user", "user_id"),
        Index("idx_kyc_vendor", "vendor_id"),
        Index("idx_kyc_type", "document_type"),
        Index("idx_kyc_verified", "is_verified"),
    )

    def __repr__(self) -> str:
        return f"<KYCDocument(id={self.id}, type={self.document_type.value}, verified={self.is_verified})>"
