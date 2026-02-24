"""
Notification service for Opent hyperlocal marketplace.

Handles notification operations including:
- Push notifications via Firebase FCM
- SMS notifications via Twilio/MSG91
- Email notifications
- In-app notification storage and retrieval
- Order event notification handlers
"""

import uuid
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from enum import Enum

from sqlalchemy import select, and_, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.notification import Notification, NotificationType
from app.models.order import Order, OrderStatus
from app.models.user import User
from app.models.vendor import Vendor
from app.core.config import settings


class NotificationError(Exception):
    """Custom exception for notification operations."""
    
    def __init__(self, message: str, code: str = "NOTIFICATION_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class NotificationService:
    """Service for notification operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.fcm_enabled = getattr(settings, "FCM_ENABLED", False)
        self.fcm_api_key = getattr(settings, "FCM_API_KEY", None)
        self.sms_enabled = getattr(settings, "SMS_ENABLED", False)
        self.sms_provider = getattr(settings, "SMS_PROVIDER", "msg91")
        self.email_enabled = getattr(settings, "EMAIL_ENABLED", False)
    
    async def send_push_notification(
        self,
        user_id: uuid.UUID,
        title: str,
        body: str,
        data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Send push notification via Firebase FCM.
        
        Args:
            user_id: User UUID
            title: Notification title
            body: Notification body
            data: Additional data payload for deep linking
            
        Returns:
            Dictionary containing send result
        """
        # Get user's device tokens
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            raise NotificationError("User not found", "USER_NOT_FOUND")
        
        # In production, send via FCM API
        # For now, just create in-app notification
        notification = await self.create_notification(
            user_id=user_id,
            type=NotificationType.SYSTEM_UPDATE,
            title=title,
            body=body,
            data=data,
        )
        
        # Mark as push sent (in production, this would be after FCM success)
        notification.push_sent = True
        notification.push_sent_at = datetime.utcnow()
        await self.db.flush()
        
        return {
            "success": True,
            "notification_id": notification.id,
            "user_id": user_id,
            "channels": ["push"],
        }
    
    async def send_sms(
        self,
        phone: str,
        message: str,
    ) -> Dict[str, Any]:
        """
        Send SMS via Twilio/MSG91.
        
        Args:
            phone: Phone number with country code
            message: SMS message content
            
        Returns:
            Dictionary containing send result
        """
        if not self.sms_enabled:
            return {
                "success": False,
                "error": "SMS not enabled",
                "phone": phone,
            }
        
        # In production, integrate with Twilio or MSG91 API
        # For now, return mock success
        
        return {
            "success": True,
            "message_id": f"sms_{uuid.uuid4().hex[:16]}",
            "phone": phone,
            "provider": self.sms_provider,
        }
    
    async def send_email(
        self,
        to_email: str,
        subject: str,
        template: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Send email notification.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            template: Email template name
            context: Template context variables
            
        Returns:
            Dictionary containing send result
        """
        if not self.email_enabled:
            return {
                "success": False,
                "error": "Email not enabled",
                "to": to_email,
            }
        
        # In production, integrate with SMTP or email service
        # For now, return mock success
        
        return {
            "success": True,
            "message_id": f"email_{uuid.uuid4().hex[:16]}",
            "to": to_email,
            "subject": subject,
            "template": template,
        }
    
    async def create_notification(
        self,
        user_id: uuid.UUID,
        type: NotificationType,
        title: str,
        body: str,
        data: Optional[Dict[str, Any]] = None,
    ) -> Notification:
        """
        Create and save a notification to the database.
        
        Args:
            user_id: User UUID
            type: Notification type
            title: Notification title
            body: Notification body
            data: Additional data payload
            
        Returns:
            Created Notification object
        """
        notification = Notification(
            user_id=user_id,
            type=type,
            title=title,
            body=body,
            data=data or {},
            is_read=False,
        )
        
        self.db.add(notification)
        await self.db.flush()
        
        return notification
    
    async def mark_notification_read(
        self,
        notification_id: uuid.UUID,
        user_id: Optional[uuid.UUID] = None,
    ) -> Notification:
        """
        Mark a notification as read.
        
        Args:
            notification_id: Notification UUID
            user_id: Optional user ID for authorization
            
        Returns:
            Updated Notification object
            
        Raises:
            NotificationError: If notification not found or unauthorized
        """
        result = await self.db.execute(
            select(Notification).where(Notification.id == notification_id)
        )
        notification = result.scalar_one_or_none()
        
        if not notification:
            raise NotificationError("Notification not found", "NOTIFICATION_NOT_FOUND")
        
        if user_id and notification.user_id != user_id:
            raise NotificationError("Not authorized", "UNAUTHORIZED")
        
        notification.mark_as_read()
        await self.db.flush()
        
        return notification
    
    async def mark_all_notifications_read(
        self,
        user_id: uuid.UUID,
    ) -> int:
        """
        Mark all notifications for a user as read.
        
        Args:
            user_id: User UUID
            
        Returns:
            Number of notifications marked as read
        """
        result = await self.db.execute(
            select(Notification).where(
                and_(
                    Notification.user_id == user_id,
                    Notification.is_read == False,
                )
            )
        )
        notifications = result.scalars().all()
        
        count = 0
        for notification in notifications:
            notification.mark_as_read()
            count += 1
        
        if count > 0:
            await self.db.flush()
        
        return count
    
    async def get_user_notifications(
        self,
        user_id: uuid.UUID,
        unread_only: bool = False,
        page: int = 1,
        page_size: int = 20,
    ) -> Dict[str, Any]:
        """
        Get notifications for a user.
        
        Args:
            user_id: User UUID
            unread_only: Only return unread notifications
            page: Page number
            page_size: Items per page
            
        Returns:
            Dictionary containing notifications and metadata
        """
        query = select(Notification).where(Notification.user_id == user_id)
        
        if unread_only:
            query = query.where(Notification.is_read == False)
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Get unread count
        unread_query = select(func.count()).where(
            and_(
                Notification.user_id == user_id,
                Notification.is_read == False,
            )
        )
        unread_result = await self.db.execute(unread_query)
        unread_count = unread_result.scalar()
        
        # Apply pagination
        query = query.order_by(desc(Notification.created_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await self.db.execute(query)
        notifications = result.scalars().all()
        
        return {
            "items": list(notifications),
            "total": total,
            "unread_count": unread_count,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size,
        }
    
    async def send_order_notification(
        self,
        order_id: uuid.UUID,
        event_type: str,
    ) -> Dict[str, Any]:
        """
        Send notifications for order events.
        
        Args:
            order_id: Order UUID
            event_type: Type of order event
            
        Returns:
            Dictionary containing notification results
        """
        # Get order with relationships
        result = await self.db.execute(
            select(Order)
            .where(Order.id == order_id)
            .options(
                selectinload(Order.customer),
                selectinload(Order.vendor).selectinload(Vendor.user),
            )
        )
        order = result.scalar_one_or_none()
        
        if not order:
            raise NotificationError("Order not found", "ORDER_NOT_FOUND")
        
        results = []
        
        # Map event types to notification types and messages
        event_configs = {
            "order_placed": {
                "customer": {
                    "type": NotificationType.ORDER_PLACED,
                    "title": "Order Placed Successfully",
                    "body": f"Your order #{order.order_number} has been placed.",
                },
                "vendor": {
                    "type": NotificationType.NEW_ORDER,
                    "title": "New Order Received",
                    "body": f"You have received a new order #{order.order_number}.",
                },
            },
            "order_accepted": {
                "customer": {
                    "type": NotificationType.ORDER_ACCEPTED,
                    "title": "Order Accepted",
                    "body": f"Your order #{order.order_number} has been accepted by the vendor.",
                },
            },
            "order_preparing": {
                "customer": {
                    "type": NotificationType.ORDER_PREPARING,
                    "title": "Order Being Prepared",
                    "body": f"Your order #{order.order_number} is being prepared.",
                },
            },
            "order_ready": {
                "customer": {
                    "type": NotificationType.ORDER_READY,
                    "title": "Order Ready",
                    "body": f"Your order #{order.order_number} is ready for pickup/delivery.",
                },
            },
            "order_out_for_delivery": {
                "customer": {
                    "type": NotificationType.ORDER_OUT_FOR_DELIVERY,
                    "title": "Out for Delivery",
                    "body": f"Your order #{order.order_number} is out for delivery. OTP: {order.delivery_otp}",
                },
            },
            "order_delivered": {
                "customer": {
                    "type": NotificationType.ORDER_DELIVERED,
                    "title": "Order Delivered",
                    "body": f"Your order #{order.order_number} has been delivered. Enjoy!",
                },
            },
            "order_cancelled": {
                "customer": {
                    "type": NotificationType.ORDER_CANCELLED,
                    "title": "Order Cancelled",
                    "body": f"Your order #{order.order_number} has been cancelled.",
                },
                "vendor": {
                    "type": NotificationType.ORDER_CANCELLED,
                    "title": "Order Cancelled",
                    "body": f"Order #{order.order_number} has been cancelled.",
                },
            },
            "payment_success": {
                "customer": {
                    "type": NotificationType.PAYMENT_SUCCESS,
                    "title": "Payment Successful",
                    "body": f"Payment for order #{order.order_number} was successful.",
                },
            },
            "payment_failed": {
                "customer": {
                    "type": NotificationType.PAYMENT_FAILED,
                    "title": "Payment Failed",
                    "body": f"Payment for order #{order.order_number} failed. Please try again.",
                },
            },
            "refund_processed": {
                "customer": {
                    "type": NotificationType.REFUND_PROCESSED,
                    "title": "Refund Processed",
                    "body": f"Refund for order #{order.order_number} has been processed.",
                },
            },
        }
        
        config = event_configs.get(event_type)
        if not config:
            return {"success": False, "error": f"Unknown event type: {event_type}"}
        
        # Send to customer
        if "customer" in config and order.customer:
            customer_config = config["customer"]
            notification = await self.create_notification(
                user_id=order.customer_id,
                type=customer_config["type"],
                title=customer_config["title"],
                body=customer_config["body"],
                data={
                    "order_id": str(order.id),
                    "order_number": order.order_number,
                    "event_type": event_type,
                },
            )
            
            # Also send push notification
            await self.send_push_notification(
                user_id=order.customer_id,
                title=customer_config["title"],
                body=customer_config["body"],
                data={
                    "order_id": str(order.id),
                    "order_number": order.order_number,
                    "event_type": event_type,
                },
            )
            
            results.append({
                "recipient": "customer",
                "user_id": str(order.customer_id),
                "notification_id": str(notification.id),
            })
        
        # Send to vendor
        if "vendor" in config and order.vendor:
            vendor_config = config["vendor"]
            notification = await self.create_notification(
                user_id=order.vendor.user_id,
                type=vendor_config["type"],
                title=vendor_config["title"],
                body=vendor_config["body"],
                data={
                    "order_id": str(order.id),
                    "order_number": order.order_number,
                    "event_type": event_type,
                },
            )
            
            # Also send push notification
            await self.send_push_notification(
                user_id=order.vendor.user_id,
                title=vendor_config["title"],
                body=vendor_config["body"],
                data={
                    "order_id": str(order.id),
                    "order_number": order.order_number,
                    "event_type": event_type,
                },
            )
            
            results.append({
                "recipient": "vendor",
                "user_id": str(order.vendor.user_id),
                "notification_id": str(notification.id),
            })
        
        return {
            "success": True,
            "order_id": str(order_id),
            "event_type": event_type,
            "notifications": results,
        }
    
    async def delete_notification(
        self,
        notification_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> bool:
        """
        Delete a notification.
        
        Args:
            notification_id: Notification UUID
            user_id: User ID for authorization
            
        Returns:
            True if deleted successfully
            
        Raises:
            NotificationError: If notification not found or unauthorized
        """
        result = await self.db.execute(
            select(Notification).where(Notification.id == notification_id)
        )
        notification = result.scalar_one_or_none()
        
        if not notification:
            raise NotificationError("Notification not found", "NOTIFICATION_NOT_FOUND")
        
        if notification.user_id != user_id:
            raise NotificationError("Not authorized", "UNAUTHORIZED")
        
        await self.db.delete(notification)
        await self.db.flush()
        
        return True
    
    async def get_notification_stats(
        self,
        user_id: uuid.UUID,
    ) -> Dict[str, Any]:
        """
        Get notification statistics for a user.
        
        Args:
            user_id: User UUID
            
        Returns:
            Dictionary containing notification statistics
        """
        # Total notifications
        total_query = select(func.count()).where(Notification.user_id == user_id)
        total_result = await self.db.execute(total_query)
        total = total_result.scalar()
        
        # Unread notifications
        unread_query = select(func.count()).where(
            and_(
                Notification.user_id == user_id,
                Notification.is_read == False,
            )
        )
        unread_result = await self.db.execute(unread_query)
        unread = unread_result.scalar()
        
        # By type
        type_query = select(
            Notification.type,
            func.count().label("count")
        ).where(
            Notification.user_id == user_id
        ).group_by(Notification.type)
        
        type_result = await self.db.execute(type_query)
        by_type = {row.type.value: row.count for row in type_result.all()}
        
        # Recent notifications (last 7 days)
        recent_query = select(func.count()).where(
            and_(
                Notification.user_id == user_id,
                Notification.created_at >= datetime.utcnow() - timedelta(days=7),
            )
        )
        recent_result = await self.db.execute(recent_query)
        recent = recent_result.scalar()
        
        return {
            "total": total,
            "unread": unread,
            "read": total - unread,
            "recent_7_days": recent,
            "by_type": by_type,
        }
