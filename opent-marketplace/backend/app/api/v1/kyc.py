"""
KYC (Know Your Customer) document management endpoints.
"""
from typing import Optional, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    get_db_session,
    get_current_user,
    get_current_verified_user,
)
from app.models.user import User, UserRole
from app.models.vendor import Vendor
from app.models.kyc_document import DocumentType
from app.schemas.kyc import (
    KYCDocumentResponse,
    KYCStatusResponse,
    KYCBankDetails,
    KYCBankDetailsUpdate,
)
from app.schemas.common import MessageResponse
from app.services.kyc import KYCService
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


@router.post("/me/kyc/documents", response_model=KYCDocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_kyc_document(
    doc_type: str = Form(..., description="Document type: shop_license, aadhaar, pan, fssai, gst, bank_statement, other"),
    document_number: Optional[str] = Form(None, description="Document identification number"),
    file: UploadFile = File(..., description="Document file (JPG, PNG, PDF, max 5MB)"),
    current_vendor: Vendor = Depends(get_current_vendor),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Upload a KYC document for the current vendor.
    
    - **doc_type**: Type of document (required)
    - **document_number**: Document ID number (optional)
    - **file**: Document file - JPG, PNG, or PDF, max 5MB (required)
    """
    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "application/pdf"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_types)}",
        )
    
    # Validate file size (5MB max)
    max_size = 5 * 1024 * 1024  # 5MB
    file_content = await file.read()
    if len(file_content) > max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size exceeds 5MB limit",
        )
    
    # Validate document type
    try:
        DocumentType(doc_type)
    except ValueError:
        valid_types = [t.value for t in DocumentType]
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid document type. Valid types: {', '.join(valid_types)}",
        )
    
    kyc_service = KYCService(db)
    
    # In a real implementation, you would upload to S3/MinIO here
    # For now, we'll create a placeholder URL
    file_data = {
        "url": f"/uploads/kyc/{current_vendor.id}/{doc_type}_{file.filename}",
        "name": file.filename,
        "size": len(file_content),
        "mime_type": file.content_type,
        "document_number": document_number,
    }
    
    try:
        document = await kyc_service.upload_document(
            vendor_id=current_vendor.id,
            user_id=current_user.id,
            doc_type=doc_type,
            file_data=file_data
        )
        await db.commit()
        
        return {
            "id": document.id,
            "vendor_id": document.vendor_id,
            "document_type": document.document_type.value,
            "document_number": document.document_number,
            "document_url": document.document_url,
            "file_name": document.file_name,
            "file_size": document.file_size,
            "mime_type": str(document.mime_type) if document.mime_type else "",
            "status": "submitted" if not document.is_verified else "verified",
            "submitted_at": document.created_at,
            "reviewed_at": document.verified_at,
            "reviewed_by": document.verified_by,
            "rejection_reason": document.rejection_reason,
            "created_at": document.created_at,
            "updated_at": document.updated_at,
            "document_type_display": document.document_type.value.replace("_", " ").title(),
            "is_expired": False,
            "days_until_expiry": None,
        }
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/me/kyc/documents", response_model=List[KYCDocumentResponse])
async def list_my_kyc_documents(
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get all KYC documents for the current vendor.
    """
    kyc_service = KYCService(db)
    documents = await kyc_service.get_vendor_documents(current_vendor.id)
    
    result = []
    for doc in documents:
        result.append({
            "id": doc.id,
            "vendor_id": doc.vendor_id,
            "document_type": doc.document_type.value,
            "document_number": doc.document_number,
            "document_url": doc.document_url,
            "file_name": doc.file_name,
            "file_size": doc.file_size,
            "mime_type": str(doc.mime_type) if doc.mime_type else "",
            "status": "verified" if doc.is_verified else ("rejected" if doc.rejection_reason else "submitted"),
            "submitted_at": doc.created_at,
            "reviewed_at": doc.verified_at,
            "reviewed_by": doc.verified_by,
            "rejection_reason": doc.rejection_reason,
            "created_at": doc.created_at,
            "updated_at": doc.updated_at,
            "document_type_display": doc.document_type.value.replace("_", " ").title(),
            "is_expired": False,
            "days_until_expiry": None,
        })
    
    return result


@router.delete("/me/kyc/documents/{doc_id}", response_model=MessageResponse)
async def delete_my_kyc_document(
    doc_id: UUID,
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Delete a KYC document.
    
    - **doc_id**: Document ID to delete
    """
    kyc_service = KYCService(db)
    
    # Verify document belongs to this vendor
    document = await kyc_service.get_document_by_id(doc_id)
    if not document or document.vendor_id != current_vendor.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    
    # Don't allow deleting verified documents
    if document.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete verified documents. Contact support.",
        )
    
    deleted = await kyc_service.delete_document(doc_id, current_vendor.id)
    if deleted:
        await db.commit()
        return {"message": "Document deleted successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete document",
        )


@router.post("/me/kyc/submit", response_model=MessageResponse)
async def submit_kyc_for_review(
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Submit KYC documents for admin review.
    """
    kyc_service = KYCService(db)
    
    try:
        result = await kyc_service.submit_kyc(current_vendor.id)
        await db.commit()
        return {"message": result["message"]}
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/me/kyc/status", response_model=KYCStatusResponse)
async def get_my_kyc_status(
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get current KYC status and document information.
    """
    kyc_service = KYCService(db)
    status = await kyc_service.get_kyc_status(current_vendor.id)
    
    # Transform documents for response
    documents = []
    for doc in status["documents"]:
        documents.append({
            "id": doc.id,
            "vendor_id": doc.vendor_id,
            "document_type": doc.document_type.value,
            "document_number": doc.document_number,
            "document_url": doc.document_url,
            "file_name": doc.file_name,
            "file_size": doc.file_size,
            "mime_type": str(doc.mime_type) if doc.mime_type else "",
            "status": "verified" if doc.is_verified else ("rejected" if doc.rejection_reason else "submitted"),
            "submitted_at": doc.created_at,
            "reviewed_at": doc.verified_at,
            "reviewed_by": doc.verified_by,
            "rejection_reason": doc.rejection_reason,
            "created_at": doc.created_at,
            "updated_at": doc.updated_at,
            "document_type_display": doc.document_type.value.replace("_", " ").title(),
            "is_expired": False,
            "days_until_expiry": None,
        })
    
    return {
        "vendor_id": status["vendor_id"],
        "overall_status": status["overall_status"],
        "documents": documents,
        "verified_count": status["verified_count"],
        "pending_count": status["pending_count"],
        "rejected_count": status["rejected_count"],
        "submitted_at": status["submitted_at"],
        "verified_at": status["verified_at"],
        "can_resubmit": status["can_submit"] and status["rejected_count"] > 0,
        "rejection_reason": None,  # Would be set if overall status is rejected
    }


@router.put("/me/bank-details", response_model=dict)
async def update_my_bank_details(
    bank_data: KYCBankDetails,
    current_vendor: Vendor = Depends(get_current_vendor),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update bank account details for the current vendor.
    
    - **account_holder_name**: Name on the bank account (required)
    - **account_number**: Bank account number (required)
    - **ifsc_code**: IFSC code (required, 11 characters)
    - **bank_name**: Bank name (optional)
    - **branch_name**: Branch name (optional)
    """
    kyc_service = KYCService(db)
    
    try:
        result = await kyc_service.update_bank_details(
            vendor_id=current_vendor.id,
            bank_data=bank_data.model_dump()
        )
        await db.commit()
        return result
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


# Admin endpoints for KYC verification

@router.get("/admin/kyc/pending", response_model=List[dict])
async def list_pending_kyc(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    List all vendors with pending KYC submissions (admin only).
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    
    from app.models.vendor import KYCStatus
    from sqlalchemy import select
    
    result = await db.execute(
        select(Vendor).where(Vendor.kyc_status == KYCStatus.SUBMITTED)
    )
    vendors = result.scalars().all()
    
    kyc_service = KYCService(db)
    
    pending_list = []
    for vendor in vendors:
        status = await kyc_service.get_kyc_status(vendor.id)
        pending_list.append({
            "vendor_id": vendor.id,
            "business_name": vendor.business_name,
            "business_type": vendor.business_type,
            "kyc_status": vendor.kyc_status.value,
            "documents_count": status["total_documents"],
            "verified_count": status["verified_count"],
            "pending_count": status["pending_count"],
        })
    
    return pending_list


@router.post("/admin/kyc/documents/{doc_id}/verify", response_model=KYCDocumentResponse)
async def verify_kyc_document(
    doc_id: UUID,
    notes: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Verify a KYC document (admin only).
    
    - **doc_id**: Document ID to verify
    - **notes**: Verification notes (optional)
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    
    kyc_service = KYCService(db)
    
    try:
        document = await kyc_service.verify_document(
            doc_id=doc_id,
            verified_by=current_user.id,
            notes=notes
        )
        await db.commit()
        
        return {
            "id": document.id,
            "vendor_id": document.vendor_id,
            "document_type": document.document_type.value,
            "document_number": document.document_number,
            "document_url": document.document_url,
            "file_name": document.file_name,
            "file_size": document.file_size,
            "mime_type": str(document.mime_type) if document.mime_type else "",
            "status": "verified",
            "submitted_at": document.created_at,
            "reviewed_at": document.verified_at,
            "reviewed_by": document.verified_by,
            "rejection_reason": None,
            "created_at": document.created_at,
            "updated_at": document.updated_at,
            "document_type_display": document.document_type.value.replace("_", " ").title(),
            "is_expired": False,
            "days_until_expiry": None,
        }
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.post("/admin/kyc/documents/{doc_id}/reject", response_model=KYCDocumentResponse)
async def reject_kyc_document(
    doc_id: UUID,
    reason: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Reject a KYC document (admin only).
    
    - **doc_id**: Document ID to reject
    - **reason**: Rejection reason (required)
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    
    if not reason:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rejection reason is required",
        )
    
    kyc_service = KYCService(db)
    
    try:
        document = await kyc_service.reject_document(
            doc_id=doc_id,
            reason=reason,
            rejected_by=current_user.id
        )
        await db.commit()
        
        return {
            "id": document.id,
            "vendor_id": document.vendor_id,
            "document_type": document.document_type.value,
            "document_number": document.document_number,
            "document_url": document.document_url,
            "file_name": document.file_name,
            "file_size": document.file_size,
            "mime_type": str(document.mime_type) if document.mime_type else "",
            "status": "rejected",
            "submitted_at": document.created_at,
            "reviewed_at": document.verified_at,
            "reviewed_by": document.verified_by,
            "rejection_reason": document.rejection_reason,
            "created_at": document.created_at,
            "updated_at": document.updated_at,
            "document_type_display": document.document_type.value.replace("_", " ").title(),
            "is_expired": False,
            "days_until_expiry": None,
        }
    except ValueError as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
