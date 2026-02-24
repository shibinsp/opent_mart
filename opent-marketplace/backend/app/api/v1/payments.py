"""
Payment API endpoints for Opent hyperlocal marketplace.

Handles payment operations:
- Payment initiation
- Payment verification
- Refund requests
- Payment status checks
- Payment gateway webhooks
- Vendor settlements
"""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, get_current_user, get_current_admin_user
from app.models.user import User
from app.schemas.payment import (
    PaymentInitiateRequest,
    PaymentInitiateResponse,
    PaymentVerifyRequest,
    PaymentRefundRequest,
    PaymentRefundResponse,
    PaymentGatewayWebhook,
    SettlementListResponse,
    CODCollectionRequest,
    CODCollectionResponse,
)
from app.schemas.common import MessageResponse
from app.services.payment import PaymentService, PaymentError

router = APIRouter()


@router.post("/payments/initiate", response_model=PaymentInitiateResponse)
async def initiate_payment(
    payment_data: PaymentInitiateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Initiate a payment for an order.
    
    - **order_id**: Order UUID to pay for
    - **method**: Payment method (upi, card, wallet, cod, netbanking)
    - **upi_id**: UPI ID (for UPI payments)
    - **card_token**: Saved card token (for card payments)
    - **save_card**: Whether to save card for future use
    """
    payment_service = PaymentService(db)
    
    try:
        result = await payment_service.create_payment_intent(
            order_id=payment_data.order_id,
            payment_method=payment_data.method,
        )
    except PaymentError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return PaymentInitiateResponse(
        payment_id=result.get("payment_id") or uuid.uuid4(),
        order_id=payment_data.order_id,
        amount=result["amount"],
        currency=result["currency"],
        status=result["status"],
        checkout_url=result.get("checkout_url"),
        payment_data=result.get("payment_data"),
    )


@router.post("/payments/verify", response_model=MessageResponse)
async def verify_payment(
    verify_data: PaymentVerifyRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Verify a payment completion.
    
    - **payment_id**: Payment ID from gateway
    - **gateway_payment_id**: Gateway payment ID
    - **signature**: Payment signature for verification
    """
    payment_service = PaymentService(db)
    
    try:
        order = await payment_service.verify_payment(
            payment_id=verify_data.gateway_payment_id,
            signature=verify_data.signature,
        )
    except PaymentError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return MessageResponse(message="Payment verified successfully")


@router.post("/payments/{payment_id}/refund", response_model=PaymentRefundResponse)
async def request_refund(
    payment_id: uuid.UUID,
    refund_data: PaymentRefundRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Request a refund for a payment.
    
    - **payment_id**: Payment UUID to refund
    - **amount**: Amount to refund (omit for full refund)
    - **reason**: Reason for refund
    """
    payment_service = PaymentService(db)
    
    try:
        result = await payment_service.process_refund(
            order_id=refund_data.payment_id,
            amount=refund_data.amount,
            reason=refund_data.reason,
        )
    except PaymentError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return PaymentRefundResponse(
        refund_id=uuid.UUID(result["refund_id"].replace("ref_", "")[:32]),
        payment_id=payment_id,
        amount=result["amount"],
        status=result["status"],
        refunded_at=result.get("refunded_at"),
    )


@router.get("/payments/{payment_id}/status")
async def get_payment_status(
    payment_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get payment status.
    
    - **payment_id**: Payment ID
    """
    payment_service = PaymentService(db)
    
    try:
        result = await payment_service.get_payment_status(payment_id)
    except PaymentError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": e.code, "message": e.message},
        )
    
    return result


@router.post("/webhooks/payment")
async def payment_webhook(
    request: Request,
    x_signature: Optional[str] = Header(None, alias="X-Signature"),
    x_webhook_secret: Optional[str] = Header(None, alias="X-Webhook-Secret"),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Receive payment gateway webhooks.
    
    This endpoint receives webhooks from payment gateways (Razorpay, Stripe)
    for payment status updates.
    
    Headers:
    - **X-Signature**: Webhook signature for verification
    - **X-Webhook-Secret**: Webhook secret
    """
    payment_service = PaymentService(db)
    
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON payload",
        )
    
    # Get signature from header or body
    signature = x_signature or payload.get("signature", "")
    
    try:
        result = await payment_service.handle_webhook(
            payload=payload,
            signature=signature,
        )
    except PaymentError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return result


@router.get("/vendors/me/settlements")
async def get_vendor_settlements(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get settlement details for the authenticated vendor.
    
    Query parameters:
    - **start_date**: Start date (ISO format)
    - **end_date**: End date (ISO format)
    """
    if not current_user.vendor_profile:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not a vendor",
        )
    
    from datetime import datetime
    
    # Parse dates
    parsed_start = None
    parsed_end = None
    
    if start_date:
        try:
            parsed_start = datetime.fromisoformat(start_date.replace("Z", "+00:00"))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid start_date format",
            )
    
    if end_date:
        try:
            parsed_end = datetime.fromisoformat(end_date.replace("Z", "+00:00"))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid end_date format",
            )
    
    payment_service = PaymentService(db)
    
    try:
        result = await payment_service.calculate_settlement(
            vendor_id=current_user.vendor_profile.id,
            start_date=parsed_start,
            end_date=parsed_end,
        )
    except PaymentError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return result


@router.post("/cod/collect", response_model=CODCollectionResponse)
async def record_cod_collection(
    collection_data: CODCollectionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Record COD collection by delivery person.
    
    - **order_id**: Order UUID
    - **amount_collected**: Amount collected
    - **delivery_person_id**: Delivery person UUID
    """
    # Verify delivery person role
    if current_user.role.value != "delivery":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only delivery personnel can record COD collection",
        )
    
    payment_service = PaymentService(db)
    
    try:
        result = await payment_service.create_cod_collection(
            order_id=collection_data.order_id,
            amount=collection_data.amount_collected,
        )
    except PaymentError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    return CODCollectionResponse(
        collection_id=result["collection_id"],
        order_id=result["order_id"],
        amount_collected=result["amount_collected"],
        collected_at=result["collected_at"],
        receipt_number=result["receipt_number"],
    )
