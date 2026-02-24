"""
Payment service for Opent hyperlocal marketplace.

Handles payment operations including:
- Payment intent creation with Razorpay/Stripe integration
- Payment verification and webhook handling
- Refund processing
- Vendor settlement calculations
- COD collection recording
"""

import uuid
import hmac
import hashlib
import json
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional, Dict, Any, List, Tuple
from enum import Enum

from sqlalchemy import select, and_, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.order import Order, OrderStatus, PaymentMethod, PaymentStatus
from app.models.vendor import Vendor
from app.models.user import User
from app.core.config import settings


class PaymentError(Exception):
    """Custom exception for payment operations."""
    
    def __init__(self, message: str, code: str = "PAYMENT_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class PaymentService:
    """Service for payment operations."""
    
    # Payment gateway configuration
    SUPPORTED_GATEWAYS = ["razorpay", "stripe"]
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.gateway = getattr(settings, "PAYMENT_GATEWAY", "razorpay")
        self.api_key = getattr(settings, "PAYMENT_API_KEY", None)
        self.api_secret = getattr(settings, "PAYMENT_API_SECRET", None)
        self.webhook_secret = getattr(settings, "PAYMENT_WEBHOOK_SECRET", None)
    
    async def create_payment_intent(
        self,
        order_id: uuid.UUID,
        payment_method: str,
    ) -> Dict[str, Any]:
        """
        Create a payment intent for an order.
        
        Args:
            order_id: Order UUID
            payment_method: Payment method (upi, card, wallet, cod, netbanking)
            
        Returns:
            Dictionary containing payment intent details
            
        Raises:
            PaymentError: If order not found or invalid payment method
        """
        # Get order
        result = await self.db.execute(
            select(Order)
            .where(Order.id == order_id)
            .options(selectinload(Order.customer))
        )
        order = result.scalar_one_or_none()
        
        if not order:
            raise PaymentError("Order not found", "ORDER_NOT_FOUND")
        
        if order.payment_status == PaymentStatus.CAPTURED:
            raise PaymentError("Payment already completed", "ALREADY_PAID")
        
        if order.payment_status == PaymentStatus.REFUNDED:
            raise PaymentError("Order has been refunded", "ORDER_REFUNDED")
        
        # Validate payment method
        try:
            method = PaymentMethod(payment_method)
        except ValueError:
            raise PaymentError(f"Invalid payment method: {payment_method}", "INVALID_METHOD")
        
        # Handle COD separately
        if method == PaymentMethod.COD:
            order.payment_method = method
            order.payment_status = PaymentStatus.PENDING
            await self.db.flush()
            
            return {
                "payment_id": None,
                "order_id": order_id,
                "amount": order.total,
                "currency": "INR",
                "status": "cod_pending",
                "payment_method": "cod",
                "message": "Cash on delivery order created",
            }
        
        # Generate payment ID (in production, this would come from the gateway)
        payment_id = f"pay_{uuid.uuid4().hex[:24]}"
        order.payment_id = payment_id
        order.payment_method = method
        await self.db.flush()
        
        # Prepare payment data based on gateway
        if self.gateway == "razorpay":
            payment_data = {
                "key": self.api_key,
                "amount": int(order.total * 100),  # Convert to paise
                "currency": "INR",
                "name": "Opent Marketplace",
                "description": f"Order #{order.order_number}",
                "order_id": payment_id,
                "prefill": {
                    "name": order.customer.full_name if order.customer else "",
                    "contact": order.customer.phone if order.customer else "",
                },
                "theme": {
                    "color": "#3399cc"
                }
            }
        elif self.gateway == "stripe":
            payment_data = {
                "client_secret": f"pi_{uuid.uuid4().hex[:24]}_secret_{uuid.uuid4().hex[:24]}",
                "publishable_key": self.api_key,
            }
        else:
            # Mock payment data for development
            payment_data = {
                "payment_id": payment_id,
                "amount": order.total,
                "currency": "INR",
            }
        
        return {
            "payment_id": payment_id,
            "order_id": order_id,
            "amount": order.total,
            "currency": "INR",
            "status": "pending",
            "payment_method": payment_method,
            "payment_data": payment_data,
        }
    
    async def verify_payment(
        self,
        payment_id: str,
        signature: Optional[str] = None,
    ) -> Order:
        """
        Verify payment completion.
        
        Args:
            payment_id: Payment gateway transaction ID
            signature: Payment signature for verification
            
        Returns:
            Updated Order object
            
        Raises:
            PaymentError: If verification fails
        """
        # Get order by payment ID
        result = await self.db.execute(
            select(Order).where(Order.payment_id == payment_id)
        )
        order = result.scalar_one_or_none()
        
        if not order:
            raise PaymentError("Payment not found", "PAYMENT_NOT_FOUND")
        
        # In production, verify signature with gateway
        if signature and self.webhook_secret:
            is_valid = self._verify_signature(payment_id, signature)
            if not is_valid:
                raise PaymentError("Invalid payment signature", "INVALID_SIGNATURE")
        
        # Update order payment status
        order.payment_status = PaymentStatus.CAPTURED
        await self.db.flush()
        
        return order
    
    def _verify_signature(self, payment_id: str, signature: str) -> bool:
        """
        Verify payment gateway signature.
        
        Args:
            payment_id: Payment ID
            signature: Signature to verify
            
        Returns:
            True if signature is valid
        """
        if not self.webhook_secret:
            return True  # Skip verification if no secret configured
        
        if self.gateway == "razorpay":
            # Razorpay signature verification
            expected_signature = hmac.new(
                self.webhook_secret.encode(),
                payment_id.encode(),
                hashlib.sha256
            ).hexdigest()
            return hmac.compare_digest(expected_signature, signature)
        
        elif self.gateway == "stripe":
            # Stripe signature verification
            try:
                # Stripe uses timestamp + payload signature
                return True  # Simplified for now
            except Exception:
                return False
        
        return True
    
    async def process_refund(
        self,
        order_id: uuid.UUID,
        amount: Optional[Decimal] = None,
        reason: str = "",
    ) -> Dict[str, Any]:
        """
        Process a refund for an order.
        
        Args:
            order_id: Order UUID
            amount: Amount to refund (None for full refund)
            reason: Refund reason
            
        Returns:
            Dictionary containing refund details
            
        Raises:
            PaymentError: If refund cannot be processed
        """
        # Get order
        result = await self.db.execute(
            select(Order).where(Order.id == order_id)
        )
        order = result.scalar_one_or_none()
        
        if not order:
            raise PaymentError("Order not found", "ORDER_NOT_FOUND")
        
        if order.payment_status != PaymentStatus.CAPTURED:
            raise PaymentError(
                f"Cannot refund order with status: {order.payment_status.value}",
                "INVALID_STATUS"
            )
        
        # Determine refund amount
        refund_amount = amount or order.total
        
        if refund_amount > order.total:
            raise PaymentError(
                f"Refund amount ({refund_amount}) exceeds order total ({order.total})",
                "INVALID_AMOUNT"
            )
        
        # In production, call payment gateway refund API
        refund_id = f"ref_{uuid.uuid4().hex[:24]}"
        
        # Update order status
        if refund_amount == order.total:
            order.payment_status = PaymentStatus.REFUNDED
            order.status = OrderStatus.REFUNDED
        else:
            order.payment_status = PaymentStatus.PENDING  # Partial refund tracking
        
        await self.db.flush()
        
        return {
            "refund_id": refund_id,
            "order_id": order_id,
            "amount": refund_amount,
            "status": "processed",
            "reason": reason,
            "refunded_at": datetime.utcnow(),
        }
    
    async def get_payment_status(
        self,
        payment_id: str,
    ) -> Dict[str, Any]:
        """
        Get payment status.
        
        Args:
            payment_id: Payment ID
            
        Returns:
            Dictionary containing payment status
        """
        result = await self.db.execute(
            select(Order).where(Order.payment_id == payment_id)
        )
        order = result.scalar_one_or_none()
        
        if not order:
            raise PaymentError("Payment not found", "PAYMENT_NOT_FOUND")
        
        return {
            "payment_id": payment_id,
            "order_id": order.id,
            "order_number": order.order_number,
            "amount": order.total,
            "status": order.payment_status.value,
            "method": order.payment_method.value,
            "created_at": order.created_at,
        }
    
    async def handle_webhook(
        self,
        payload: Dict[str, Any],
        signature: str,
    ) -> Dict[str, Any]:
        """
        Handle payment gateway webhook.
        
        Args:
            payload: Webhook payload
            signature: Webhook signature
            
        Returns:
            Dictionary containing processing result
        """
        # Verify webhook signature
        if self.webhook_secret:
            payload_str = json.dumps(payload, sort_keys=True)
            expected_signature = hmac.new(
                self.webhook_secret.encode(),
                payload_str.encode(),
                hashlib.sha256
            ).hexdigest()
            
            if not hmac.compare_digest(expected_signature, signature):
                raise PaymentError("Invalid webhook signature", "INVALID_SIGNATURE")
        
        # Process webhook event
        event = payload.get("event", "")
        
        if "payment.captured" in event or "payment_intent.succeeded" in event:
            # Payment successful
            payment_id = payload.get("payload", {}).get("payment", {}).get("entity", {}).get("id")
            if payment_id:
                await self.verify_payment(payment_id)
            
            return {"status": "success", "event": event}
        
        elif "payment.failed" in event or "payment_intent.payment_failed" in event:
            # Payment failed
            payment_id = payload.get("payload", {}).get("payment", {}).get("entity", {}).get("id")
            if payment_id:
                result = await self.db.execute(
                    select(Order).where(Order.payment_id == payment_id)
                )
                order = result.scalar_one_or_none()
                if order:
                    order.payment_status = PaymentStatus.FAILED
                    await self.db.flush()
            
            return {"status": "failed", "event": event}
        
        elif "refund.processed" in event:
            # Refund processed
            return {"status": "refunded", "event": event}
        
        return {"status": "ignored", "event": event}
    
    async def calculate_settlement(
        self,
        vendor_id: uuid.UUID,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Calculate vendor settlement for a date range.
        
        Args:
            vendor_id: Vendor UUID
            start_date: Start date (default: 30 days ago)
            end_date: End date (default: now)
            
        Returns:
            Dictionary containing settlement details
        """
        # Get vendor
        result = await self.db.execute(
            select(Vendor).where(Vendor.id == vendor_id)
        )
        vendor = result.scalar_one_or_none()
        
        if not vendor:
            raise PaymentError("Vendor not found", "VENDOR_NOT_FOUND")
        
        # Set default date range
        if not end_date:
            end_date = datetime.utcnow()
        if not start_date:
            start_date = end_date - timedelta(days=30)
        
        # Get completed orders in date range
        result = await self.db.execute(
            select(Order).where(
                and_(
                    Order.vendor_id == vendor_id,
                    Order.status == OrderStatus.DELIVERED,
                    Order.payment_status == PaymentStatus.CAPTURED,
                    Order.delivered_at >= start_date,
                    Order.delivered_at <= end_date,
                )
            )
        )
        orders = result.scalars().all()
        
        # Calculate totals
        total_sales = sum(order.total for order in orders)
        commission_rate = vendor.commission_rate
        commission_amount = total_sales * (commission_rate / 100)
        net_amount = total_sales - commission_amount
        
        # Calculate by payment method
        method_breakdown = {}
        for order in orders:
            method = order.payment_method.value
            if method not in method_breakdown:
                method_breakdown[method] = {"count": 0, "amount": Decimal("0.00")}
            method_breakdown[method]["count"] += 1
            method_breakdown[method]["amount"] += order.total
        
        return {
            "vendor_id": vendor_id,
            "vendor_name": vendor.business_name,
            "period": {
                "start": start_date,
                "end": end_date,
            },
            "summary": {
                "total_orders": len(orders),
                "total_sales": total_sales,
                "commission_rate": commission_rate,
                "commission_amount": commission_amount,
                "net_amount": net_amount,
            },
            "breakdown_by_method": method_breakdown,
            "orders": [
                {
                    "order_id": order.id,
                    "order_number": order.order_number,
                    "amount": order.total,
                    "delivered_at": order.delivered_at,
                    "payment_method": order.payment_method.value,
                }
                for order in orders
            ],
        }
    
    async def create_cod_collection(
        self,
        order_id: uuid.UUID,
        amount: Decimal,
    ) -> Dict[str, Any]:
        """
        Record COD collection.
        
        Args:
            order_id: Order UUID
            amount: Amount collected
            
        Returns:
            Dictionary containing collection details
        """
        # Get order
        result = await self.db.execute(
            select(Order).where(Order.id == order_id)
        )
        order = result.scalar_one_or_none()
        
        if not order:
            raise PaymentError("Order not found", "ORDER_NOT_FOUND")
        
        if order.payment_method != PaymentMethod.COD:
            raise PaymentError("Order is not COD", "NOT_COD_ORDER")
        
        if order.payment_status == PaymentStatus.CAPTURED:
            raise PaymentError("Payment already collected", "ALREADY_COLLECTED")
        
        # Validate amount
        if amount != order.total:
            raise PaymentError(
                f"Collection amount ({amount}) does not match order total ({order.total})",
                "AMOUNT_MISMATCH"
            )
        
        # Update order
        order.payment_status = PaymentStatus.CAPTURED
        await self.db.flush()
        
        # Generate receipt number
        receipt_number = f"COD-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
        
        return {
            "collection_id": uuid.uuid4(),
            "order_id": order_id,
            "order_number": order.order_number,
            "amount_collected": amount,
            "collected_at": datetime.utcnow(),
            "receipt_number": receipt_number,
        }
