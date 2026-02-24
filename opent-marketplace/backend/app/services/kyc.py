"""
KYC (Know Your Customer) service for document management and verification.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID

from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.kyc_document import KYCDocument, DocumentType
from app.models.vendor import Vendor, KYCStatus


class KYCService:
    """Service class for KYC document operations."""
    
    # Required documents by business type
    REQUIRED_DOCUMENTS = {
        "grocery": ["shop_license", "aadhaar", "pan"],
        "dairy": ["shop_license", "aadhaar", "pan", "fssai"],
        "bakery": ["shop_license", "aadhaar", "pan", "fssai"],
        "pharmacy": ["shop_license", "aadhaar", "pan", "drug_license"],
        "general": ["shop_license", "aadhaar", "pan"],
    }
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def upload_document(
        self,
        vendor_id: UUID,
        user_id: UUID,
        doc_type: str,
        file_data: Dict[str, Any]
    ) -> KYCDocument:
        """
        Upload a new KYC document.
        
        Args:
            vendor_id: Vendor UUID
            user_id: User UUID (document owner)
            doc_type: Document type (shop_license, aadhaar, pan, etc.)
            file_data: File information (url, name, size, mime_type)
            
        Returns:
            Created KYC document
            
        Raises:
            ValueError: If invalid document type or file data
        """
        # Validate document type
        try:
            document_type = DocumentType(doc_type)
        except ValueError:
            raise ValueError(f"Invalid document type: {doc_type}")
        
        # Check if document already exists for this type
        existing = await self.db.execute(
            select(KYCDocument).where(
                and_(
                    KYCDocument.vendor_id == vendor_id,
                    KYCDocument.document_type == document_type
                )
            )
        )
        existing_doc = existing.scalar_one_or_none()
        
        if existing_doc:
            # Update existing document
            existing_doc.document_url = file_data.get("url")
            existing_doc.file_name = file_data.get("name")
            existing_doc.file_size = file_data.get("size", 0)
            existing_doc.mime_type = file_data.get("mime_type", "")
            existing_doc.is_verified = False
            existing_doc.verified_by = None
            existing_doc.verified_at = None
            existing_doc.rejection_reason = None
            self.db.add(existing_doc)
            await self.db.flush()
            await self.db.refresh(existing_doc)
            return existing_doc
        
        # Create new document
        document = KYCDocument(
            user_id=user_id,
            vendor_id=vendor_id,
            document_type=document_type,
            document_number=file_data.get("document_number"),
            document_url=file_data.get("url"),
            file_name=file_data.get("name"),
            file_size=file_data.get("size", 0),
            mime_type=file_data.get("mime_type", ""),
            is_verified=False,
        )
        
        self.db.add(document)
        await self.db.flush()
        await self.db.refresh(document)
        
        return document
    
    async def get_vendor_documents(self, vendor_id: UUID) -> List[KYCDocument]:
        """
        Get all documents for a vendor.
        
        Args:
            vendor_id: Vendor UUID
            
        Returns:
            List of KYC documents
        """
        result = await self.db.execute(
            select(KYCDocument)
            .where(KYCDocument.vendor_id == vendor_id)
            .order_by(KYCDocument.created_at.desc())
        )
        return list(result.scalars().all())
    
    async def get_document_by_id(self, doc_id: UUID) -> Optional[KYCDocument]:
        """
        Get a document by ID.
        
        Args:
            doc_id: Document UUID
            
        Returns:
            KYC document or None
        """
        result = await self.db.execute(
            select(KYCDocument).where(KYCDocument.id == doc_id)
        )
        return result.scalar_one_or_none()
    
    async def verify_document(
        self,
        doc_id: UUID,
        verified_by: UUID,
        notes: Optional[str] = None
    ) -> KYCDocument:
        """
        Verify a KYC document (admin only).
        
        Args:
            doc_id: Document UUID
            verified_by: Admin user ID
            notes: Optional verification notes
            
        Returns:
            Verified document
            
        Raises:
            ValueError: If document not found
        """
        document = await self.get_document_by_id(doc_id)
        if not document:
            raise ValueError("Document not found")
        
        document.is_verified = True
        document.verified_by = verified_by
        document.verified_at = datetime.utcnow()
        document.notes = notes
        document.rejection_reason = None
        
        self.db.add(document)
        await self.db.flush()
        await self.db.refresh(document)
        
        return document
    
    async def reject_document(
        self,
        doc_id: UUID,
        reason: str,
        rejected_by: Optional[UUID] = None
    ) -> KYCDocument:
        """
        Reject a KYC document.
        
        Args:
            doc_id: Document UUID
            reason: Rejection reason
            rejected_by: Admin user ID (optional)
            
        Returns:
            Rejected document
            
        Raises:
            ValueError: If document not found
        """
        document = await self.get_document_by_id(doc_id)
        if not document:
            raise ValueError("Document not found")
        
        document.is_verified = False
        document.rejection_reason = reason
        if rejected_by:
            document.verified_by = rejected_by
        document.verified_at = datetime.utcnow()
        
        self.db.add(document)
        await self.db.flush()
        await self.db.refresh(document)
        
        return document
    
    async def delete_document(self, doc_id: UUID, vendor_id: UUID) -> bool:
        """
        Delete a KYC document.
        
        Args:
            doc_id: Document UUID
            vendor_id: Vendor UUID (for verification)
            
        Returns:
            True if deleted, False otherwise
        """
        document = await self.get_document_by_id(doc_id)
        if not document or document.vendor_id != vendor_id:
            return False
        
        await self.db.delete(document)
        await self.db.flush()
        return True
    
    async def get_kyc_status(self, vendor_id: UUID) -> Dict[str, Any]:
        """
        Get comprehensive KYC status for a vendor.
        
        Args:
            vendor_id: Vendor UUID
            
        Returns:
            KYC status information
        """
        documents = await self.get_vendor_documents(vendor_id)
        vendor = await self.db.execute(select(Vendor).where(Vendor.id == vendor_id))
        vendor_obj = vendor.scalar_one_or_none()
        
        verified_count = sum(1 for d in documents if d.is_verified)
        pending_count = sum(1 for d in documents if not d.is_verified and not d.rejection_reason)
        rejected_count = sum(1 for d in documents if d.rejection_reason)
        
        # Get required documents for business type
        required_types = []
        if vendor_obj:
            required_types = self.REQUIRED_DOCUMENTS.get(vendor_obj.business_type, [])
        
        uploaded_types = [d.document_type.value for d in documents]
        missing_types = [t for t in required_types if t not in uploaded_types]
        
        return {
            "vendor_id": vendor_id,
            "overall_status": vendor_obj.kyc_status.value if vendor_obj else "pending",
            "documents": documents,
            "verified_count": verified_count,
            "pending_count": pending_count,
            "rejected_count": rejected_count,
            "total_documents": len(documents),
            "required_documents": required_types,
            "missing_documents": missing_types,
            "can_submit": len(missing_types) == 0 and rejected_count == 0,
            "submitted_at": vendor_obj.created_at if vendor_obj else None,
            "verified_at": None,  # Would be set when all docs verified
        }
    
    async def submit_kyc(self, vendor_id: UUID) -> Dict[str, Any]:
        """
        Submit KYC documents for review.
        
        Args:
            vendor_id: Vendor UUID
            
        Returns:
            Submission result
            
        Raises:
            ValueError: If KYC cannot be submitted
        """
        status = await self.get_kyc_status(vendor_id)
        
        if not status["can_submit"]:
            raise ValueError("Cannot submit KYC: missing or rejected documents")
        
        vendor = await self.db.execute(select(Vendor).where(Vendor.id == vendor_id))
        vendor_obj = vendor.scalar_one_or_none()
        
        if not vendor_obj:
            raise ValueError("Vendor not found")
        
        if vendor_obj.kyc_status == KYCStatus.VERIFIED:
            raise ValueError("KYC already verified")
        
        # Update vendor KYC status
        vendor_obj.kyc_status = KYCStatus.SUBMITTED
        self.db.add(vendor_obj)
        await self.db.flush()
        
        return {
            "vendor_id": vendor_id,
            "status": "submitted",
            "submitted_at": datetime.utcnow(),
            "documents_count": status["total_documents"],
            "message": "KYC documents submitted for review"
        }
    
    async def update_bank_details(
        self,
        vendor_id: UUID,
        bank_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update vendor bank details.
        
        Note: In a real implementation, this would store bank details
        in a separate table or use a payment provider's API.
        
        Args:
            vendor_id: Vendor UUID
            bank_data: Bank account details
            
        Returns:
            Updated bank details
        """
        # Validate IFSC code format
        ifsc = bank_data.get("ifsc_code", "")
        if len(ifsc) != 11 or not ifsc[:4].isalpha() or ifsc[4] != '0':
            raise ValueError("Invalid IFSC code format")
        
        # In a real implementation, this would:
        # 1. Store in a bank_details table
        # 2. Trigger penny drop verification
        # 3. Update vendor record with verification status
        
        # For now, we'll store as a special KYC document type
        vendor = await self.db.execute(select(Vendor).where(Vendor.id == vendor_id))
        vendor_obj = vendor.scalar_one_or_none()
        
        if not vendor_obj:
            raise ValueError("Vendor not found")
        
        # Check if bank statement document exists
        existing = await self.db.execute(
            select(KYCDocument).where(
                and_(
                    KYCDocument.vendor_id == vendor_id,
                    KYCDocument.document_type == DocumentType.BANK_STATEMENT
                )
            )
        )
        bank_doc = existing.scalar_one_or_none()
        
        # Create or update bank statement document with bank details in notes
        bank_info = {
            "account_holder_name": bank_data.get("account_holder_name"),
            "account_number": bank_data.get("account_number"),
            "ifsc_code": ifsc,
            "bank_name": bank_data.get("bank_name"),
            "branch_name": bank_data.get("branch_name"),
        }
        
        if bank_doc:
            bank_doc.notes = str(bank_info)
            self.db.add(bank_doc)
        else:
            # Create placeholder document for bank details
            document = KYCDocument(
                user_id=vendor_obj.user_id,
                vendor_id=vendor_id,
                document_type=DocumentType.BANK_STATEMENT,
                document_url="",  # No file for bank details
                file_name="bank_details",
                file_size=0,
                mime_type="application/json",
                notes=str(bank_info),
                is_verified=False,
            )
            self.db.add(document)
        
        await self.db.flush()
        
        return {
            "vendor_id": vendor_id,
            "account_holder_name": bank_data.get("account_holder_name"),
            "account_number_masked": self._mask_account_number(bank_data.get("account_number", "")),
            "ifsc_code": ifsc,
            "bank_name": bank_data.get("bank_name"),
            "branch_name": bank_data.get("branch_name"),
            "is_verified": False,
            "message": "Bank details updated successfully"
        }
    
    def _mask_account_number(self, account_number: str) -> str:
        """Mask account number for display."""
        if len(account_number) <= 4:
            return "****"
        return "*" * (len(account_number) - 4) + account_number[-4:]
    
    async def get_required_documents(self, business_type: str) -> Dict[str, Any]:
        """
        Get required documents for a business type.
        
        Args:
            business_type: Type of business
            
        Returns:
            Required and optional documents
        """
        required = self.REQUIRED_DOCUMENTS.get(business_type, [])
        
        all_doc_types = [dt.value for dt in DocumentType]
        optional = [t for t in all_doc_types if t not in required]
        
        doc_info = {
            "shop_license": {"name": "Shop License", "description": "Business/shop registration certificate", "is_mandatory": True},
            "aadhaar": {"name": "Aadhaar Card", "description": "Identity proof of owner", "is_mandatory": True},
            "pan": {"name": "PAN Card", "description": "Tax identification number", "is_mandatory": True},
            "fssai": {"name": "FSSAI License", "description": "Food Safety and Standards Authority license", "is_mandatory": False},
            "gst": {"name": "GST Registration", "description": "GST certificate if applicable", "is_mandatory": False},
            "bank_statement": {"name": "Bank Statement", "description": "Recent bank statement for verification", "is_mandatory": False},
            "other": {"name": "Other Document", "description": "Any other supporting document", "is_mandatory": False},
        }
        
        return {
            "business_type": business_type,
            "required_documents": [{"type": t, **doc_info.get(t, {})} for t in required],
            "optional_documents": [{"type": t, **doc_info.get(t, {})} for t in optional],
        }
