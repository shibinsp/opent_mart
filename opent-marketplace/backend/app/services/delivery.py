"""
Delivery service for managing delivery staff and order deliveries.

Handles delivery staff management, order assignments, status tracking,
and real-time location updates for the hyperlocal marketplace.
"""
import math
import random
import string
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional, List, Dict, Any
from uuid import UUID

from sqlalchemy import select, and_, or_, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole
from app.models.vendor import Vendor
from app.models.order import Order, OrderStatus
from app.models.notification import Notification, NotificationType


class DeliveryService:
    """Service class for delivery-related operations."""
    
    # Earth's radius in kilometers for distance calculation
    EARTH_RADIUS_KM = 6371.0
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    # ==================== Delivery Staff Management ====================
    
    async def create_delivery_staff(
        self, 
        vendor_id: UUID, 
        staff_data: Dict[str, Any]
    ) -> User:
        """
        Create a new delivery staff member for a vendor.
        
        Args:
            vendor_id: Vendor UUID
            staff_data: Staff data including phone, full_name, password, vehicle_type
            
        Returns:
            Newly created delivery staff user
            
        Raises:
            ValueError: If phone already exists or invalid data
        """
        from app.core.security import get_password_hash
        
        # Check if phone already exists
        phone = "".join(c for c in staff_data.get("phone", "") if c.isdigit())
        existing = await self.db.execute(select(User).where(User.phone == phone))
        if existing.scalar_one_or_none():
            raise ValueError("Phone number already registered")
        
        # Create delivery staff user
        db_user = User(
            phone=phone,
            email=staff_data.get("email"),
            full_name=staff_data.get("full_name"),
            role=UserRole.DELIVERY,
            password_hash=get_password_hash(staff_data.get("password", self._generate_temp_password())),
            is_verified=True,  # Auto-verify delivery staff
        )
        
        self.db.add(db_user)
        await self.db.flush()
        await self.db.refresh(db_user)
        
        # Store vendor association in user metadata (can be extended with separate table)
        # For now, we track this through orders and a simple mapping
        
        return db_user
    
    async def get_delivery_staff_by_id(self, staff_id: UUID) -> Optional[User]:
        """
        Get delivery staff by ID.
        
        Args:
            staff_id: Staff UUID
            
        Returns:
            User object or None
        """
        result = await self.db.execute(
            select(User).where(
                and_(
                    User.id == staff_id,
                    User.role == UserRole.DELIVERY,
                    User.is_active == True
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def get_vendor_delivery_staff(self, vendor_id: UUID) -> List[User]:
        """
        Get all delivery staff assigned to a vendor.
        
        Note: This implementation assumes delivery staff are linked through orders.
        For a more robust solution, consider a separate vendor_delivery_staff table.
        
        Args:
            vendor_id: Vendor UUID
            
        Returns:
            List of delivery staff users
        """
        # Get unique delivery staff who have delivered for this vendor
        result = await self.db.execute(
            select(User).distinct()
            .join(Order, Order.delivery_person_id == User.id)
            .where(
                and_(
                    Order.vendor_id == vendor_id,
                    User.role == UserRole.DELIVERY,
                    User.is_active == True
                )
            )
        )
        return list(result.scalars().all())
    
    async def update_delivery_staff(
        self, 
        staff_id: UUID, 
        update_data: Dict[str, Any]
    ) -> User:
        """
        Update delivery staff information.
        
        Args:
            staff_id: Staff UUID
            update_data: Data to update
            
        Returns:
            Updated user
            
        Raises:
            ValueError: If staff not found
        """
        staff = await self.get_delivery_staff_by_id(staff_id)
        if not staff:
            raise ValueError("Delivery staff not found")
        
        # Update allowed fields
        allowed_fields = ["full_name", "email", "avatar_url"]
        for field in allowed_fields:
            if field in update_data and update_data[field] is not None:
                setattr(staff, field, update_data[field])
        
        # Handle password update separately
        if "password" in update_data and update_data["password"]:
            from app.core.security import get_password_hash
            staff.password_hash = get_password_hash(update_data["password"])
        
        self.db.add(staff)
        await self.db.flush()
        await self.db.refresh(staff)
        
        return staff
    
    async def delete_delivery_staff(self, staff_id: UUID) -> None:
        """
        Soft delete a delivery staff member (deactivate).
        
        Args:
            staff_id: Staff UUID
            
        Raises:
            ValueError: If staff not found
        """
        staff = await self.get_delivery_staff_by_id(staff_id)
        if not staff:
            raise ValueError("Delivery staff not found")
        
        staff.is_active = False
        self.db.add(staff)
        await self.db.flush()
    
    async def toggle_availability(self, staff_id: UUID, is_available: bool) -> User:
        """
        Toggle delivery staff availability status.
        
        Args:
            staff_id: Staff UUID
            is_available: New availability status
            
        Returns:
            Updated user
            
        Raises:
            ValueError: If staff not found
        """
        staff = await self.get_delivery_staff_by_id(staff_id)
        if not staff:
            raise ValueError("Delivery staff not found")
        
        # Store availability in a metadata field or separate table
        # For now, we can track this through a custom attribute
        staff.is_available = is_available  # This will need model update
        
        self.db.add(staff)
        await self.db.flush()
        await self.db.refresh(staff)
        
        return staff
    
    async def update_location(
        self, 
        staff_id: UUID, 
        lat: float, 
        lng: float
    ) -> Dict[str, Any]:
        """
        Update delivery staff GPS location.
        
        Args:
            staff_id: Staff UUID
            lat: Latitude
            lng: Longitude
            
        Returns:
            Location update confirmation
            
        Raises:
            ValueError: If staff not found or invalid coordinates
        """
        if not (-90 <= lat <= 90) or not (-180 <= lng <= 180):
            raise ValueError("Invalid coordinates")
        
        staff = await self.get_delivery_staff_by_id(staff_id)
        if not staff:
            raise ValueError("Delivery staff not found")
        
        # Store location - in production, use Redis or a location tracking table
        location_data = {
            "staff_id": str(staff_id),
            "latitude": lat,
            "longitude": lng,
            "updated_at": datetime.utcnow().isoformat()
        }
        
        # TODO: Store in Redis or location tracking table
        # For now, return the location data
        
        return location_data
    
    # ==================== Delivery Order Management ====================
    
    async def get_available_deliveries(
        self, 
        staff_id: UUID,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Order]:
        """
        Get orders available for delivery assignment.
        
        Args:
            staff_id: Staff UUID
            filters: Optional filters (status, vendor_id, etc.)
            
        Returns:
            List of orders ready for delivery
        """
        filters = filters or {}
        
        # Build query for orders ready for delivery
        query = select(Order).where(
            and_(
                Order.status.in_([
                    OrderStatus.READY,
                    OrderStatus.OUT_FOR_DELIVERY
                ]),
                or_(
                    Order.delivery_person_id == staff_id,
                    Order.delivery_person_id.is_(None)
                )
            )
        )
        
        # Apply additional filters
        if filters.get("vendor_id"):
            query = query.where(Order.vendor_id == filters["vendor_id"])
        
        if filters.get("status"):
            query = query.where(Order.status == filters["status"])
        
        # Order by ready time (oldest first)
        query = query.order_by(Order.placed_at)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def accept_delivery(self, order_id: UUID, staff_id: UUID) -> Order:
        """
        Accept a delivery assignment.
        
        Args:
            order_id: Order UUID
            staff_id: Staff UUID
            
        Returns:
            Updated order
            
        Raises:
            ValueError: If order not found or already assigned
        """
        order = await self._get_order_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        if order.delivery_person_id and order.delivery_person_id != staff_id:
            raise ValueError("Order already assigned to another delivery person")
        
        if order.status not in [OrderStatus.READY, OrderStatus.PREPARING]:
            raise ValueError(f"Order cannot be accepted in {order.status.value} status")
        
        # Assign delivery person
        order.delivery_person_id = staff_id
        
        self.db.add(order)
        await self.db.flush()
        await self.db.refresh(order)
        
        # Create notification for customer
        await self._create_notification(
            user_id=order.customer_id,
            type=NotificationType.DELIVERY_ASSIGNED,
            title="Delivery Person Assigned",
            body=f"Your order {order.order_number} has been assigned to a delivery person",
            data={"order_id": str(order_id), "order_number": order.order_number}
        )
        
        return order
    
    async def update_delivery_status(
        self, 
        order_id: UUID, 
        status: str, 
        staff_id: UUID
    ) -> Order:
        """
        Update delivery status for an order.
        
        Args:
            order_id: Order UUID
            status: New status
            staff_id: Staff UUID
            
        Returns:
            Updated order
            
        Raises:
            ValueError: If invalid status transition
        """
        order = await self._get_order_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        if order.delivery_person_id != staff_id:
            raise ValueError("Order not assigned to this delivery person")
        
        # Validate status transition
        valid_transitions = {
            OrderStatus.READY.value: [OrderStatus.OUT_FOR_DELIVERY.value],
            OrderStatus.OUT_FOR_DELIVERY.value: [OrderStatus.DELIVERED.value, OrderStatus.CANCELLED.value],
        }
        
        current_status = order.status.value
        if status not in valid_transitions.get(current_status, []):
            raise ValueError(f"Invalid status transition from {current_status} to {status}")
        
        # Update status
        order.status = OrderStatus(status)
        
        # Update timestamps based on status
        if status == OrderStatus.OUT_FOR_DELIVERY.value:
            order.delivery_otp = self._generate_delivery_otp()
        
        self.db.add(order)
        await self.db.flush()
        await self.db.refresh(order)
        
        # Create notification for customer
        await self._notify_customer_status_update(order)
        
        return order
    
    async def pickup_order(self, order_id: UUID, staff_id: UUID) -> Order:
        """
        Mark order as picked up from vendor.
        
        Args:
            order_id: Order UUID
            staff_id: Staff UUID
            
        Returns:
            Updated order
        """
        order = await self._get_order_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        if order.delivery_person_id != staff_id:
            raise ValueError("Order not assigned to this delivery person")
        
        if order.status != OrderStatus.READY:
            raise ValueError(f"Order cannot be picked up in {order.status.value} status")
        
        order.status = OrderStatus.OUT_FOR_DELIVERY
        order.delivery_otp = self._generate_delivery_otp()
        
        self.db.add(order)
        await self.db.flush()
        await self.db.refresh(order)
        
        # Notify customer
        await self._create_notification(
            user_id=order.customer_id,
            type=NotificationType.ORDER_OUT_FOR_DELIVERY,
            title="Out for Delivery",
            body=f"Your order {order.order_number} is on the way! OTP: {order.delivery_otp}",
            data={
                "order_id": str(order_id),
                "order_number": order.order_number,
                "otp": order.delivery_otp
            }
        )
        
        return order
    
    async def start_delivery(self, order_id: UUID, staff_id: UUID) -> Order:
        """
        Start delivery trip to customer.
        
        Args:
            order_id: Order UUID
            staff_id: Staff UUID
            
        Returns:
            Updated order
        """
        order = await self._get_order_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        if order.delivery_person_id != staff_id:
            raise ValueError("Order not assigned to this delivery person")
        
        if order.status != OrderStatus.OUT_FOR_DELIVERY:
            raise ValueError(f"Order not ready for delivery start: {order.status.value}")
        
        # In a real implementation, start location tracking
        # For now, just confirm the status
        
        return order
    
    async def mark_arrived(self, order_id: UUID, staff_id: UUID) -> Order:
        """
        Mark as arrived at customer location.
        
        Args:
            order_id: Order UUID
            staff_id: Staff UUID
            
        Returns:
            Updated order
        """
        order = await self._get_order_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        if order.delivery_person_id != staff_id:
            raise ValueError("Order not assigned to this delivery person")
        
        if order.status != OrderStatus.OUT_FOR_DELIVERY:
            raise ValueError(f"Order not out for delivery: {order.status.value}")
        
        # Notify customer that delivery person has arrived
        await self._create_notification(
            user_id=order.customer_id,
            type=NotificationType.ORDER_OUT_FOR_DELIVERY,
            title="Delivery Person Arrived",
            body=f"Your delivery person has arrived with order {order.order_number}",
            data={"order_id": str(order_id), "order_number": order.order_number}
        )
        
        return order
    
    async def complete_delivery(
        self, 
        order_id: UUID, 
        otp: str, 
        photo_url: Optional[str], 
        staff_id: UUID
    ) -> Order:
        """
        Complete delivery with OTP verification.
        
        Args:
            order_id: Order UUID
            otp: 4-digit delivery OTP
            photo_url: Optional delivery photo proof URL
            staff_id: Staff UUID
            
        Returns:
            Updated order
            
        Raises:
            ValueError: If OTP is invalid
        """
        order = await self._get_order_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        if order.delivery_person_id != staff_id:
            raise ValueError("Order not assigned to this delivery person")
        
        if order.status != OrderStatus.OUT_FOR_DELIVERY:
            raise ValueError(f"Order not out for delivery: {order.status.value}")
        
        # Verify OTP
        if order.delivery_otp != otp:
            raise ValueError("Invalid delivery OTP")
        
        # Complete delivery
        order.status = OrderStatus.DELIVERED
        order.delivered_at = datetime.utcnow()
        
        self.db.add(order)
        await self.db.flush()
        await self.db.refresh(order)
        
        # Notify customer
        await self._create_notification(
            user_id=order.customer_id,
            type=NotificationType.ORDER_DELIVERED,
            title="Order Delivered",
            body=f"Your order {order.order_number} has been delivered successfully!",
            data={"order_id": str(order_id), "order_number": order.order_number}
        )
        
        return order
    
    async def get_delivery_route(self, order_id: UUID) -> Dict[str, Any]:
        """
        Get navigation route for delivery.
        
        Args:
            order_id: Order UUID
            
        Returns:
            Route information with waypoints
        """
        order = await self._get_order_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        # Get vendor location
        vendor_result = await self.db.execute(
            select(Vendor).where(Vendor.id == order.vendor_id)
        )
        vendor = vendor_result.scalar_one_or_none()
        
        if not vendor:
            raise ValueError("Vendor not found")
        
        # Get customer location from delivery address
        customer_location = order.delivery_address.get("location", {})
        
        route = {
            "order_id": str(order_id),
            "waypoints": [
                {
                    "type": "pickup",
                    "name": vendor.business_name,
                    "address": vendor.address,
                    "latitude": float(vendor.latitude),
                    "longitude": float(vendor.longitude)
                },
                {
                    "type": "dropoff",
                    "name": order.delivery_address.get("name", "Customer"),
                    "address": order.delivery_address.get("full_address", ""),
                    "latitude": customer_location.get("latitude"),
                    "longitude": customer_location.get("longitude")
                }
            ],
            "estimated_distance_km": None,  # Would calculate based on coordinates
            "estimated_duration_min": None,  # Would use routing service
        }
        
        # Calculate distance if coordinates available
        if customer_location.get("latitude") and customer_location.get("longitude"):
            distance = self._calculate_distance(
                float(vendor.latitude),
                float(vendor.longitude),
                float(customer_location["latitude"]),
                float(customer_location["longitude"])
            )
            route["estimated_distance_km"] = round(distance, 2)
            # Rough estimate: 5 min per km in urban areas
            route["estimated_duration_min"] = int(distance * 5)
        
        return route
    
    async def get_delivery_history(
        self, 
        staff_id: UUID, 
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Order]:
        """
        Get delivery history for a staff member.
        
        Args:
            staff_id: Staff UUID
            filters: Optional filters (from_date, to_date, status)
            
        Returns:
            List of delivered orders
        """
        filters = filters or {}
        
        query = select(Order).where(
            and_(
                Order.delivery_person_id == staff_id,
                Order.status == OrderStatus.DELIVERED
            )
        )
        
        # Apply date filters
        if filters.get("from_date"):
            query = query.where(Order.delivered_at >= filters["from_date"])
        
        if filters.get("to_date"):
            query = query.where(Order.delivered_at <= filters["to_date"])
        
        # Order by delivery date (newest first)
        query = query.order_by(desc(Order.delivered_at))
        
        # Apply limit
        if filters.get("limit"):
            query = query.limit(filters["limit"])
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_delivery_stats(self, staff_id: UUID) -> Dict[str, Any]:
        """
        Get delivery performance statistics.
        
        Args:
            staff_id: Staff UUID
            
        Returns:
            Statistics dictionary
        """
        # Total deliveries
        total_result = await self.db.execute(
            select(func.count(Order.id))
            .where(
                and_(
                    Order.delivery_person_id == staff_id,
                    Order.status == OrderStatus.DELIVERED
                )
            )
        )
        total_deliveries = total_result.scalar() or 0
        
        # Today's deliveries
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        today_result = await self.db.execute(
            select(func.count(Order.id))
            .where(
                and_(
                    Order.delivery_person_id == staff_id,
                    Order.status == OrderStatus.DELIVERED,
                    Order.delivered_at >= today_start
                )
            )
        )
        today_deliveries = today_result.scalar() or 0
        
        # This week's deliveries
        week_start = today_start - timedelta(days=today_start.weekday())
        week_result = await self.db.execute(
            select(func.count(Order.id))
            .where(
                and_(
                    Order.delivery_person_id == staff_id,
                    Order.status == OrderStatus.DELIVERED,
                    Order.delivered_at >= week_start
                )
            )
        )
        week_deliveries = week_result.scalar() or 0
        
        # Average delivery time (in minutes)
        avg_time_result = await self.db.execute(
            select(
                func.avg(
                    func.extract('epoch', Order.delivered_at - Order.accepted_at) / 60
                )
            )
            .where(
                and_(
                    Order.delivery_person_id == staff_id,
                    Order.status == OrderStatus.DELIVERED,
                    Order.delivered_at.isnot(None),
                    Order.accepted_at.isnot(None)
                )
            )
        )
        avg_delivery_time = avg_time_result.scalar()
        
        # Current active orders
        active_result = await self.db.execute(
            select(func.count(Order.id))
            .where(
                and_(
                    Order.delivery_person_id == staff_id,
                    Order.status.in_([
                        OrderStatus.READY,
                        OrderStatus.OUT_FOR_DELIVERY
                    ])
                )
            )
        )
        active_orders = active_result.scalar() or 0
        
        # Rating (placeholder - would come from review system)
        avg_rating = Decimal("4.5")  # Placeholder
        
        return {
            "staff_id": str(staff_id),
            "total_deliveries": total_deliveries,
            "today_deliveries": today_deliveries,
            "week_deliveries": week_deliveries,
            "active_orders": active_orders,
            "average_delivery_time_min": round(avg_delivery_time, 1) if avg_delivery_time else None,
            "average_rating": float(avg_rating),
            "completion_rate": 100.0 if total_deliveries > 0 else 0.0,
        }
    
    # ==================== Helper Methods ====================
    
    async def _get_order_by_id(self, order_id: UUID) -> Optional[Order]:
        """Get order by ID."""
        result = await self.db.execute(select(Order).where(Order.id == order_id))
        return result.scalar_one_or_none()
    
    def _generate_delivery_otp(self) -> str:
        """Generate a 4-digit delivery OTP."""
        return ''.join(random.choices(string.digits, k=4))
    
    def _generate_temp_password(self) -> str:
        """Generate a temporary password."""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=12))
    
    def _calculate_distance(
        self,
        lat1: float,
        lng1: float,
        lat2: float,
        lng2: float
    ) -> float:
        """
        Calculate distance between two coordinates using Haversine formula.
        
        Args:
            lat1: Starting latitude
            lng1: Starting longitude
            lat2: Ending latitude
            lng2: Ending longitude
            
        Returns:
            Distance in kilometers
        """
        # Convert to radians
        lat1_rad = math.radians(lat1)
        lng1_rad = math.radians(lng1)
        lat2_rad = math.radians(lat2)
        lng2_rad = math.radians(lng2)
        
        # Haversine formula
        dlat = lat2_rad - lat1_rad
        dlng = lng2_rad - lng1_rad
        
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlng / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return self.EARTH_RADIUS_KM * c
    
    async def _create_notification(
        self,
        user_id: UUID,
        type: NotificationType,
        title: str,
        body: str,
        data: Optional[Dict[str, Any]] = None
    ) -> Notification:
        """Create a notification for a user."""
        notification = Notification(
            user_id=user_id,
            type=type,
            title=title,
            body=body,
            data=data or {}
        )
        self.db.add(notification)
        await self.db.flush()
        await self.db.refresh(notification)
        return notification
    
    async def _notify_customer_status_update(self, order: Order) -> None:
        """Send notification for order status update."""
        status_messages = {
            OrderStatus.OUT_FOR_DELIVERY: ("Out for Delivery", "Your order is on the way!"),
            OrderStatus.DELIVERED: ("Delivered", "Your order has been delivered!"),
        }
        
        if order.status in status_messages:
            title, body = status_messages[order.status]
            await self._create_notification(
                user_id=order.customer_id,
                type=NotificationType.ORDER_OUT_FOR_DELIVERY if order.status == OrderStatus.OUT_FOR_DELIVERY else NotificationType.ORDER_DELIVERED,
                title=title,
                body=f"{body} Order: {order.order_number}",
                data={"order_id": str(order.id), "order_number": order.order_number}
            )
