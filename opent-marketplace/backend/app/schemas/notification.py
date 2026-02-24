"""
Notification schemas for Opent hyperlocal marketplace.
"""
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class NotificationType:
    """Notification type constants."""
    ORDER_PLACED = "order_placed"
    ORDER_ACCEPTED = "order_accepted"
    ORDER_REJECTED = "order_rejected"
    ORDER_READY = "order_ready"
    ORDER_OUT_FOR_DELIVERY = "order_out_for_delivery"
    ORDER_DELIVERED = "order_delivered"
    ORDER_CANCELLED = "order_cancelled"
    NEW_ORDER = "new_order"  # For vendors
    LOW_STOCK = "low_stock"
    STOCK_OUT = "stock_out"
    PAYMENT_RECEIVED = "payment_received"
    SETTLEMENT_PROCESSED = "settlement_processed"
    KYC_STATUS = "kyc_status"
    VENDOR_APPROVED = "vendor_approved"
    VENDOR_REJECTED = "vendor_rejected"
    DELIVERY_ASSIGNED = "delivery_assigned"
    DELIVERY_REMINDER = "delivery_reminder"
    PROMOTIONAL = "promotional"
    SYSTEM = "system"


class NotificationChannel:
    """Notification channel constants."""
    PUSH = "push"
    SMS = "sms"
    EMAIL = "email"
    IN_APP = "in_app"


class NotificationBase(BaseModel):
    """Base schema with common notification fields."""
    user_id: UUID
    type: str = Field(..., pattern=r"^(order_placed|order_accepted|order_rejected|order_ready|order_out_for_delivery|order_delivered|order_cancelled|new_order|low_stock|stock_out|payment_received|settlement_processed|kyc_status|vendor_approved|vendor_rejected|delivery_assigned|delivery_reminder|promotional|system)$")
    title: str = Field(..., max_length=200)
    body: str = Field(..., max_length=1000)
    data: Optional[Dict[str, Any]] = None
    image_url: Optional[str] = Field(None, max_length=500)
    action_url: Optional[str] = Field(None, max_length=500)
    priority: str = Field(default="normal", pattern=r"^(low|normal|high|urgent)$")


class NotificationCreate(NotificationBase):
    """Schema for creating a notification."""
    channels: List[str] = Field(default=["push"], description="Channels to send notification on")


class NotificationUpdate(BaseModel):
    """Schema for updating a notification (marking as read)."""
    is_read: bool = True


class NotificationInDB(NotificationBase):
    """Schema for notification as stored in database."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    is_read: bool = False
    read_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    failed_at: Optional[datetime] = None
    failure_reason: Optional[str] = None
    created_at: datetime


class NotificationResponse(NotificationInDB):
    """Schema for notification API response."""
    time_ago: Optional[str] = None


class NotificationListResponse(BaseModel):
    """Schema for paginated notification list response."""
    model_config = ConfigDict(from_attributes=True)

    items: List[NotificationResponse]
    total: int
    unread_count: int
    page: int
    page_size: int
    pages: int


class NotificationPreferences(BaseModel):
    """Schema for user notification preferences."""
    model_config = ConfigDict(from_attributes=True)

    user_id: UUID
    push_enabled: bool = True
    sms_enabled: bool = True
    email_enabled: bool = True
    order_updates_push: bool = True
    order_updates_sms: bool = False
    promotional_push: bool = True
    promotional_sms: bool = False
    promotional_email: bool = True
    low_stock_push: bool = True  # For vendors
    settlement_push: bool = True  # For vendors
    quiet_hours_start: Optional[int] = Field(None, ge=0, le=23)
    quiet_hours_end: Optional[int] = Field(None, ge=0, le=23)


class NotificationPreferencesUpdate(BaseModel):
    """Schema for updating notification preferences."""
    push_enabled: Optional[bool] = None
    sms_enabled: Optional[bool] = None
    email_enabled: Optional[bool] = None
    order_updates_push: Optional[bool] = None
    order_updates_sms: Optional[bool] = None
    promotional_push: Optional[bool] = None
    promotional_sms: Optional[bool] = None
    promotional_email: Optional[bool] = None
    low_stock_push: Optional[bool] = None
    settlement_push: Optional[bool] = None
    quiet_hours_start: Optional[int] = Field(None, ge=0, le=23)
    quiet_hours_end: Optional[int] = Field(None, ge=0, le=23)


class NotificationMarkReadRequest(BaseModel):
    """Schema for marking notifications as read."""
    notification_ids: Optional[List[UUID]] = None  # If None, mark all as read


class NotificationDeviceToken(BaseModel):
    """Schema for registering FCM/APNs device token."""
    user_id: UUID
    device_token: str = Field(..., min_length=10, max_length=500)
    device_type: str = Field(..., pattern=r"^(ios|android|web)$")
    app_version: Optional[str] = Field(None, max_length=50)


class NotificationSendRequest(BaseModel):
    """Schema for sending a notification (admin/system)."""
    user_ids: Optional[List[UUID]] = None  # If None, send to all
    type: str
    title: str = Field(..., max_length=200)
    body: str = Field(..., max_length=1000)
    data: Optional[Dict[str, Any]] = None
    channels: List[str] = ["push"]
    scheduled_at: Optional[datetime] = None


class NotificationStats(BaseModel):
    """Schema for notification statistics."""
    model_config = ConfigDict(from_attributes=True)

    total_sent: int
    total_delivered: int
    total_failed: int
    delivery_rate: float
    by_type: Dict[str, int]
    by_channel: Dict[str, int]
