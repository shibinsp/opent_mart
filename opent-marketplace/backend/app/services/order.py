"""
Order service for Opent hyperlocal marketplace.

Handles order lifecycle including:
- Order creation with stock locking
- Status transitions and state machine
- Vendor order management
- Delivery assignment and OTP verification
"""

import uuid
import random
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional, List, Dict, Any, Tuple
from enum import Enum

from sqlalchemy import select, and_, or_, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.order import Order, OrderStatus, PaymentMethod, PaymentStatus
from app.models.order_item import OrderItem
from app.models.cart import Cart, CartItem
from app.models.product import Product
from app.models.vendor import Vendor
from app.models.address import Address
from app.models.user import User
from app.schemas.order import (
    OrderCreate,
    OrderFilterParams,
    OrderStatusUpdate,
    OrderAcceptRequest,
    OrderRejectionRequest,
    OrderCancellationRequest,
)


class OrderError(Exception):
    """Custom exception for order operations."""
    
    def __init__(self, message: str, code: str = "ORDER_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class OrderService:
    """Service for order operations."""
    
    # Valid status transitions
    VALID_TRANSITIONS = {
        OrderStatus.PENDING: [OrderStatus.ACCEPTED, OrderStatus.CANCELLED],
        OrderStatus.ACCEPTED: [OrderStatus.PREPARING, OrderStatus.CANCELLED],
        OrderStatus.PREPARING: [OrderStatus.READY, OrderStatus.CANCELLED],
        OrderStatus.READY: [OrderStatus.OUT_FOR_DELIVERY, OrderStatus.CANCELLED],
        OrderStatus.OUT_FOR_DELIVERY: [OrderStatus.DELIVERED, OrderStatus.CANCELLED],
        OrderStatus.DELIVERED: [OrderStatus.REFUNDED],
        OrderStatus.CANCELLED: [],
        OrderStatus.REFUNDED: [],
    }
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    def _generate_order_number(self) -> str:
        """Generate unique order number."""
        date_prefix = datetime.utcnow().strftime("ORD-%Y%m%d-")
        # Generate random 5-digit suffix
        suffix = ''.join(random.choices('0123456789', k=5))
        return f"{date_prefix}{suffix}"
    
    def generate_delivery_otp(self) -> str:
        """Generate 4-digit delivery OTP."""
        return ''.join(random.choices('0123456789', k=4))
    
    async def create_order(
        self,
        user_id: uuid.UUID,
        order_data: OrderCreate,
    ) -> Order:
        """
        Create a new order from cart.
        
        Args:
            user_id: Customer user ID
            order_data: Order creation data
            
        Returns:
            Created Order object
            
        Raises:
            OrderError: If validation fails or stock insufficient
        """
        # Check idempotency - prevent duplicate orders
        result = await self.db.execute(
            select(Order).where(Order.idempotency_key == order_data.idempotency_key)
        )
        existing_order = result.scalar_one_or_none()
        if existing_order:
            return existing_order
        
        # Get user's cart
        result = await self.db.execute(
            select(Cart)
            .where(Cart.user_id == user_id)
            .options(selectinload(Cart.items).selectinload(CartItem.product))
        )
        cart = result.scalar_one_or_none()
        
        if not cart or not cart.items:
            raise OrderError("Cart is empty", "EMPTY_CART")
        
        # Get delivery address
        result = await self.db.execute(
            select(Address).where(
                and_(
                    Address.id == order_data.delivery_address.id if hasattr(order_data.delivery_address, 'id') else False,
                    Address.user_id == user_id,
                )
            )
        )
        address = result.scalar_one_or_none()
        
        if not address and hasattr(order_data.delivery_address, 'id'):
            # Address ID provided but not found
            raise OrderError("Delivery address not found", "ADDRESS_NOT_FOUND")
        
        # Use address from order_data if provided as snapshot
        if hasattr(order_data.delivery_address, 'model_dump'):
            address_snapshot = order_data.delivery_address.model_dump()
        else:
            address_snapshot = {
                "recipient_name": address.recipient_name if address else "",
                "phone": address.phone if address else "",
                "address_line1": address.address_line1 if address else "",
                "address_line2": address.address_line2 if address else None,
                "landmark": address.landmark if address else None,
                "city": address.city if address else "",
                "state": address.state if address else "",
                "pincode": address.pincode if address else "",
                "latitude": str(address.latitude) if address and address.latitude else None,
                "longitude": str(address.longitude) if address and address.longitude else None,
            }
        
        # Group items by vendor
        vendor_items: Dict[uuid.UUID, List[CartItem]] = {}
        for item in cart.items:
            vendor_id = item.product.vendor_id
            if vendor_id not in vendor_items:
                vendor_items[vendor_id] = []
            vendor_items[vendor_id].append(item)
        
        # For simplicity, create one order per vendor
        # In production, you might want to create multiple orders
        vendor_id = list(vendor_items.keys())[0]
        items = vendor_items[vendor_id]
        
        # Validate stock for all items
        for item in items:
            if item.quantity > item.product.stock_quantity:
                raise OrderError(
                    f"Insufficient stock for {item.product.name}. "
                    f"Available: {item.product.stock_quantity}",
                    "INSUFFICIENT_STOCK"
                )
            if not item.product.is_active:
                raise OrderError(
                    f"Product {item.product.name} is no longer available",
                    "PRODUCT_UNAVAILABLE"
                )
        
        # Calculate totals
        subtotal = sum(item.total_price for item in items)
        delivery_fee = Decimal("0.00")  # Calculate based on vendor config
        discount = Decimal("0.00")  # Apply coupon if provided
        tax = Decimal("0.00")  # Calculate tax
        total = subtotal + delivery_fee - discount + tax
        
        # Create order
        order = Order(
            order_number=self._generate_order_number(),
            customer_id=user_id,
            vendor_id=vendor_id,
            status=OrderStatus.PENDING,
            subtotal=subtotal,
            delivery_fee=delivery_fee,
            discount=discount,
            tax=tax,
            total=total,
            payment_method=PaymentMethod(order_data.payment_method),
            payment_status=PaymentStatus.PENDING,
            delivery_address=address_snapshot,
            delivery_slot_start=order_data.delivery_slot_start,
            delivery_slot_end=order_data.delivery_slot_end,
            customer_notes=order_data.customer_notes,
            idempotency_key=order_data.idempotency_key,
        )
        self.db.add(order)
        await self.db.flush()
        
        # Create order items and lock stock
        for cart_item in items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=cart_item.product_id,
                product_name=cart_item.product_name,
                quantity=cart_item.quantity,
                unit_price=cart_item.unit_price,
                total_price=cart_item.total_price,
                notes=cart_item.notes,
            )
            self.db.add(order_item)
            
            # Lock stock (reduce available quantity)
            cart_item.product.stock_quantity -= cart_item.quantity
        
        # Clear cart items for this vendor
        for item in items:
            await self.db.delete(item)
        
        await self.db.flush()
        
        return order
    
    async def get_order_by_id(
        self,
        order_id: uuid.UUID,
        include_items: bool = True,
    ) -> Optional[Order]:
        """
        Get order by ID.
        
        Args:
            order_id: Order ID
            include_items: Whether to load order items
            
        Returns:
            Order object or None
        """
        query = select(Order).where(Order.id == order_id)
        
        if include_items:
            query = query.options(
                selectinload(Order.items),
                selectinload(Order.vendor),
                selectinload(Order.customer),
                selectinload(Order.delivery_person),
            )
        
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def get_order_by_number(self, order_number: str) -> Optional[Order]:
        """
        Get order by order number.
        
        Args:
            order_number: Human-readable order number
            
        Returns:
            Order object or None
        """
        result = await self.db.execute(
            select(Order)
            .where(Order.order_number == order_number)
            .options(
                selectinload(Order.items),
                selectinload(Order.vendor),
                selectinload(Order.customer),
                selectinload(Order.delivery_person),
            )
        )
        return result.scalar_one_or_none()
    
    async def get_user_orders(
        self,
        user_id: uuid.UUID,
        filters: Optional[OrderFilterParams] = None,
    ) -> Tuple[List[Order], int]:
        """
        Get orders for a customer.
        
        Args:
            user_id: Customer user ID
            filters: Optional filter parameters
            
        Returns:
            Tuple of (orders list, total count)
        """
        query = select(Order).where(Order.customer_id == user_id)
        
        # Apply filters
        if filters:
            if filters.status:
                query = query.where(Order.status == OrderStatus(filters.status))
            if filters.from_date:
                query = query.where(Order.placed_at >= filters.from_date)
            if filters.to_date:
                query = query.where(Order.placed_at <= filters.to_date)
            if filters.payment_status:
                query = query.where(Order.payment_status == PaymentStatus(filters.payment_status))
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        page = filters.page if filters else 1
        page_size = filters.page_size if filters else 20
        query = query.order_by(desc(Order.placed_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        # Load relationships
        query = query.options(
            selectinload(Order.items),
            selectinload(Order.vendor),
        )
        
        result = await self.db.execute(query)
        orders = result.scalars().all()
        
        return list(orders), total
    
    async def get_vendor_orders(
        self,
        vendor_id: uuid.UUID,
        filters: Optional[OrderFilterParams] = None,
    ) -> Tuple[List[Order], int]:
        """
        Get orders for a vendor.
        
        Args:
            vendor_id: Vendor ID
            filters: Optional filter parameters
            
        Returns:
            Tuple of (orders list, total count)
        """
        query = select(Order).where(Order.vendor_id == vendor_id)
        
        # Apply filters
        if filters:
            if filters.status:
                query = query.where(Order.status == OrderStatus(filters.status))
            if filters.from_date:
                query = query.where(Order.placed_at >= filters.from_date)
            if filters.to_date:
                query = query.where(Order.placed_at <= filters.to_date)
            if filters.payment_status:
                query = query.where(Order.payment_status == PaymentStatus(filters.payment_status))
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        page = filters.page if filters else 1
        page_size = filters.page_size if filters else 20
        query = query.order_by(desc(Order.placed_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        # Load relationships
        query = query.options(
            selectinload(Order.items),
            selectinload(Order.customer),
            selectinload(Order.delivery_person),
        )
        
        result = await self.db.execute(query)
        orders = result.scalars().all()
        
        return list(orders), total
    
    async def update_order_status(
        self,
        order_id: uuid.UUID,
        status: str,
        user_id: uuid.UUID,
    ) -> Order:
        """
        Update order status with state machine validation.
        
        Args:
            order_id: Order ID
            status: New status
            user_id: User making the change
            
        Returns:
            Updated Order object
            
        Raises:
            OrderError: If status transition is invalid
        """
        order = await self.get_order_by_id(order_id)
        if not order:
            raise OrderError("Order not found", "ORDER_NOT_FOUND")
        
        new_status = OrderStatus(status)
        current_status = order.status
        
        # Validate transition
        if new_status not in self.VALID_TRANSITIONS.get(current_status, []):
            raise OrderError(
                f"Invalid status transition from {current_status.value} to {new_status.value}",
                "INVALID_TRANSITION"
            )
        
        # Update status
        order.status = new_status
        
        # Update timestamps based on status
        if new_status == OrderStatus.ACCEPTED:
            order.accepted_at = datetime.utcnow()
        elif new_status == OrderStatus.DELIVERED:
            order.delivered_at = datetime.utcnow()
            order.delivery_otp = None  # Clear OTP after delivery
        elif new_status == OrderStatus.CANCELLED:
            order.cancelled_at = datetime.utcnow()
            # Restore stock
            await self._restore_stock(order_id)
        elif new_status == OrderStatus.OUT_FOR_DELIVERY:
            # Generate OTP for delivery verification
            order.delivery_otp = self.generate_delivery_otp()
        
        await self.db.flush()
        return order
    
    async def accept_order(
        self,
        order_id: uuid.UUID,
        vendor_id: uuid.UUID,
        estimated_ready_time: Optional[datetime] = None,
    ) -> Order:
        """
        Vendor accepts an order.
        
        Args:
            order_id: Order ID
            vendor_id: Vendor ID
            estimated_ready_time: Optional estimated ready time
            
        Returns:
            Updated Order object
        """
        order = await self.get_order_by_id(order_id)
        if not order:
            raise OrderError("Order not found", "ORDER_NOT_FOUND")
        
        if order.vendor_id != vendor_id:
            raise OrderError("Not authorized to accept this order", "UNAUTHORIZED")
        
        if order.status != OrderStatus.PENDING:
            raise OrderError(
                f"Cannot accept order in {order.status.value} status",
                "INVALID_STATUS"
            )
        
        order.status = OrderStatus.ACCEPTED
        order.accepted_at = datetime.utcnow()
        
        await self.db.flush()
        return order
    
    async def reject_order(
        self,
        order_id: uuid.UUID,
        vendor_id: uuid.UUID,
        reason: str,
    ) -> Order:
        """
        Vendor rejects an order.
        
        Args:
            order_id: Order ID
            vendor_id: Vendor ID
            reason: Rejection reason
            
        Returns:
            Updated Order object
        """
        order = await self.get_order_by_id(order_id)
        if not order:
            raise OrderError("Order not found", "ORDER_NOT_FOUND")
        
        if order.vendor_id != vendor_id:
            raise OrderError("Not authorized to reject this order", "UNAUTHORIZED")
        
        if order.status != OrderStatus.PENDING:
            raise OrderError(
                f"Cannot reject order in {order.status.value} status",
                "INVALID_STATUS"
            )
        
        order.status = OrderStatus.CANCELLED
        order.cancelled_at = datetime.utcnow()
        order.cancellation_reason = f"Vendor rejected: {reason}"
        
        # Restore stock
        await self._restore_stock(order_id)
        
        await self.db.flush()
        return order
    
    async def assign_delivery_person(
        self,
        order_id: uuid.UUID,
        delivery_person_id: uuid.UUID,
    ) -> Order:
        """
        Assign a delivery person to an order.
        
        Args:
            order_id: Order ID
            delivery_person_id: Delivery person user ID
            
        Returns:
            Updated Order object
        """
        order = await self.get_order_by_id(order_id)
        if not order:
            raise OrderError("Order not found", "ORDER_NOT_FOUND")
        
        # Verify delivery person exists and has delivery role
        result = await self.db.execute(
            select(User).where(
                and_(
                    User.id == delivery_person_id,
                    User.role == "delivery",
                    User.is_active == True,
                )
            )
        )
        delivery_person = result.scalar_one_or_none()
        
        if not delivery_person:
            raise OrderError("Invalid delivery person", "INVALID_DELIVERY_PERSON")
        
        order.delivery_person_id = delivery_person_id
        
        await self.db.flush()
        return order
    
    async def verify_delivery_otp(
        self,
        order_id: uuid.UUID,
        otp: str,
    ) -> Tuple[bool, Order]:
        """
        Verify delivery OTP.
        
        Args:
            order_id: Order ID
            otp: 4-digit OTP
            
        Returns:
            Tuple of (is_valid, order)
        """
        order = await self.get_order_by_id(order_id)
        if not order:
            raise OrderError("Order not found", "ORDER_NOT_FOUND")
        
        if order.status != OrderStatus.OUT_FOR_DELIVERY:
            raise OrderError("Order is not out for delivery", "INVALID_STATUS")
        
        if not order.delivery_otp:
            raise OrderError("No OTP generated for this order", "NO_OTP")
        
        is_valid = order.delivery_otp == otp
        
        if is_valid:
            order.status = OrderStatus.DELIVERED
            order.delivered_at = datetime.utcnow()
            order.delivery_otp = None
            await self.db.flush()
        
        return is_valid, order
    
    async def cancel_order(
        self,
        order_id: uuid.UUID,
        user_id: uuid.UUID,
        reason: str,
        cancelled_by: str = "customer",
    ) -> Order:
        """
        Cancel an order.
        
        Args:
            order_id: Order ID
            user_id: User ID requesting cancellation
            reason: Cancellation reason
            cancelled_by: Who is cancelling (customer, vendor, system)
            
        Returns:
            Updated Order object
        """
        order = await self.get_order_by_id(order_id)
        if not order:
            raise OrderError("Order not found", "ORDER_NOT_FOUND")
        
        # Check authorization
        if cancelled_by == "customer" and order.customer_id != user_id:
            raise OrderError("Not authorized to cancel this order", "UNAUTHORIZED")
        
        if cancelled_by == "vendor" and order.vendor_id != user_id:
            raise OrderError("Not authorized to cancel this order", "UNAUTHORIZED")
        
        # Check if order can be cancelled
        if order.status in [OrderStatus.DELIVERED, OrderStatus.CANCELLED, OrderStatus.REFUNDED]:
            raise OrderError(
                f"Cannot cancel order in {order.status.value} status",
                "INVALID_STATUS"
            )
        
        order.status = OrderStatus.CANCELLED
        order.cancelled_at = datetime.utcnow()
        order.cancellation_reason = f"[{cancelled_by.upper()}] {reason}"
        
        # Restore stock
        await self._restore_stock(order_id)
        
        await self.db.flush()
        return order
    
    async def _restore_stock(self, order_id: uuid.UUID) -> None:
        """
        Restore stock for cancelled order items.
        
        Args:
            order_id: Order ID
        """
        result = await self.db.execute(
            select(OrderItem).where(OrderItem.order_id == order_id)
        )
        items = result.scalars().all()
        
        for item in items:
            result = await self.db.execute(
                select(Product).where(Product.id == item.product_id)
            )
            product = result.scalar_one_or_none()
            
            if product:
                product.stock_quantity += item.quantity
        
        await self.db.flush()
    
    async def get_order_tracking(self, order_id: uuid.UUID) -> Dict[str, Any]:
        """
        Get order tracking information.
        
        Args:
            order_id: Order ID
            
        Returns:
            Dictionary with tracking information
        """
        order = await self.get_order_by_id(order_id)
        if not order:
            raise OrderError("Order not found", "ORDER_NOT_FOUND")
        
        # Build timeline
        timeline = []
        
        timeline.append({
            "status": "placed",
            "timestamp": order.placed_at,
            "description": "Order placed successfully",
        })
        
        if order.accepted_at:
            timeline.append({
                "status": "accepted",
                "timestamp": order.accepted_at,
                "description": "Order accepted by vendor",
            })
        
        if order.status in [OrderStatus.PREPARING, OrderStatus.READY, OrderStatus.OUT_FOR_DELIVERY, OrderStatus.DELIVERED]:
            timeline.append({
                "status": "preparing",
                "timestamp": order.accepted_at,  # Approximate
                "description": "Order is being prepared",
            })
        
        if order.status in [OrderStatus.READY, OrderStatus.OUT_FOR_DELIVERY, OrderStatus.DELIVERED]:
            timeline.append({
                "status": "ready",
                "timestamp": None,
                "description": "Order is ready for pickup",
            })
        
        if order.status in [OrderStatus.OUT_FOR_DELIVERY, OrderStatus.DELIVERED]:
            timeline.append({
                "status": "out_for_delivery",
                "timestamp": None,
                "description": "Order is out for delivery",
            })
        
        if order.delivered_at:
            timeline.append({
                "status": "delivered",
                "timestamp": order.delivered_at,
                "description": "Order delivered successfully",
            })
        
        return {
            "order_id": order.id,
            "order_number": order.order_number,
            "status": order.status.value,
            "status_display": self._get_status_display(order.status),
            "placed_at": order.placed_at,
            "estimated_delivery": order.delivery_slot_end,
            "delivery_person": {
                "name": order.delivery_person.full_name if order.delivery_person else None,
                "phone": order.delivery_person.phone if order.delivery_person else None,
            } if order.delivery_person else None,
            "timeline": timeline,
        }
    
    def _get_status_display(self, status: OrderStatus) -> str:
        """Get human-readable status display."""
        status_map = {
            OrderStatus.PENDING: "Pending",
            OrderStatus.ACCEPTED: "Accepted",
            OrderStatus.PREPARING: "Preparing",
            OrderStatus.READY: "Ready",
            OrderStatus.OUT_FOR_DELIVERY: "Out for Delivery",
            OrderStatus.DELIVERED: "Delivered",
            OrderStatus.CANCELLED: "Cancelled",
            OrderStatus.REFUNDED: "Refunded",
        }
        return status_map.get(status, status.value)
