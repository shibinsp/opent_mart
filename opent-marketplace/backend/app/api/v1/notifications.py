"""
Notification API endpoints for Opent hyperlocal marketplace.

Handles notification operations:
- List notifications
- Mark notifications as read
- Delete notifications
- Update notification preferences
"""

import uuid
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, get_current_user
from app.models.user import User
from app.schemas.notification import (
    NotificationListResponse,
    NotificationResponse,
    NotificationUpdate,
    NotificationPreferences,
    NotificationPreferencesUpdate,
    NotificationMarkReadRequest,
)
from app.schemas.common import MessageResponse
from app.services.notification import NotificationService, NotificationError

router = APIRouter()


def _notification_to_response(notification) -> NotificationResponse:
    """Convert notification model to response schema."""
    from datetime import datetime
    
    # Calculate time ago
    time_ago = None
    if notification.created_at:
        delta = datetime.utcnow() - notification.created_at
        if delta.days > 0:
            time_ago = f"{delta.days}d ago"
        elif delta.seconds // 3600 > 0:
            time_ago = f"{delta.seconds // 3600}h ago"
        elif delta.seconds // 60 > 0:
            time_ago = f"{delta.seconds // 60}m ago"
        else:
            time_ago = "just now"
    
    return NotificationResponse(
        id=notification.id,
        user_id=notification.user_id,
        type=notification.type.value,
        title=notification.title,
        body=notification.body,
        data=notification.data,
        image_url=notification.image_url,
        action_url=None,  # Not in model, but in schema
        priority="normal",  # Default priority
        is_read=notification.is_read,
        read_at=notification.read_at,
        sent_at=notification.push_sent_at,
        delivered_at=None,  # Not tracked separately
        failed_at=None,
        failure_reason=None,
        created_at=notification.created_at,
        time_ago=time_ago,
    )


@router.get("/notifications", response_model=NotificationListResponse)
async def list_notifications(
    unread_only: bool = Query(False, description="Only return unread notifications"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get list of notifications for the current user.
    
    Query parameters:
    - **unread_only**: Only return unread notifications (default: false)
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    """
    notification_service = NotificationService(db)
    
    try:
        result = await notification_service.get_user_notifications(
            user_id=current_user.id,
            unread_only=unread_only,
            page=page,
            page_size=page_size,
        )
    except NotificationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": e.code, "message": e.message},
        )
    
    # Convert to response schema
    notification_responses = [
        _notification_to_response(n) for n in result["items"]
    ]
    
    return NotificationListResponse(
        items=notification_responses,
        total=result["total"],
        unread_count=result["unread_count"],
        page=result["page"],
        page_size=result["page_size"],
        pages=result["pages"],
    )


@router.patch("/notifications/{notification_id}/read", response_model=NotificationResponse)
async def mark_notification_read(
    notification_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Mark a notification as read.
    
    - **notification_id**: Notification UUID to mark as read
    """
    notification_service = NotificationService(db)
    
    try:
        notification = await notification_service.mark_notification_read(
            notification_id=notification_id,
            user_id=current_user.id,
        )
    except NotificationError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": e.code, "message": e.message},
        )
    
    return _notification_to_response(notification)


@router.patch("/notifications/read-all", response_model=MessageResponse)
async def mark_all_notifications_read(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Mark all notifications as read for the current user.
    """
    notification_service = NotificationService(db)
    
    count = await notification_service.mark_all_notifications_read(
        user_id=current_user.id,
    )
    
    return MessageResponse(
        message=f"{count} notification(s) marked as read"
    )


@router.delete("/notifications/{notification_id}", response_model=MessageResponse)
async def delete_notification(
    notification_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Delete a notification.
    
    - **notification_id**: Notification UUID to delete
    """
    notification_service = NotificationService(db)
    
    try:
        await notification_service.delete_notification(
            notification_id=notification_id,
            user_id=current_user.id,
        )
    except NotificationError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": e.code, "message": e.message},
        )
    
    return MessageResponse(message="Notification deleted successfully")


@router.put("/notifications/preferences", response_model=NotificationPreferences)
async def update_notification_preferences(
    preferences: NotificationPreferencesUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update notification preferences for the current user.
    
    All fields are optional - only provided fields will be updated.
    """
    # In a full implementation, this would update a NotificationPreferences model
    # For now, we'll return the updated preferences
    
    # Default preferences
    current_preferences = {
        "user_id": current_user.id,
        "push_enabled": True,
        "sms_enabled": True,
        "email_enabled": True,
        "order_updates_push": True,
        "order_updates_sms": False,
        "promotional_push": True,
        "promotional_sms": False,
        "promotional_email": True,
        "low_stock_push": True,
        "settlement_push": True,
        "quiet_hours_start": None,
        "quiet_hours_end": None,
    }
    
    # Update with provided values
    if preferences.push_enabled is not None:
        current_preferences["push_enabled"] = preferences.push_enabled
    if preferences.sms_enabled is not None:
        current_preferences["sms_enabled"] = preferences.sms_enabled
    if preferences.email_enabled is not None:
        current_preferences["email_enabled"] = preferences.email_enabled
    if preferences.order_updates_push is not None:
        current_preferences["order_updates_push"] = preferences.order_updates_push
    if preferences.order_updates_sms is not None:
        current_preferences["order_updates_sms"] = preferences.order_updates_sms
    if preferences.promotional_push is not None:
        current_preferences["promotional_push"] = preferences.promotional_push
    if preferences.promotional_sms is not None:
        current_preferences["promotional_sms"] = preferences.promotional_sms
    if preferences.promotional_email is not None:
        current_preferences["promotional_email"] = preferences.promotional_email
    if preferences.low_stock_push is not None:
        current_preferences["low_stock_push"] = preferences.low_stock_push
    if preferences.settlement_push is not None:
        current_preferences["settlement_push"] = preferences.settlement_push
    if preferences.quiet_hours_start is not None:
        current_preferences["quiet_hours_start"] = preferences.quiet_hours_start
    if preferences.quiet_hours_end is not None:
        current_preferences["quiet_hours_end"] = preferences.quiet_hours_end
    
    return NotificationPreferences(**current_preferences)


@router.get("/notifications/preferences", response_model=NotificationPreferences)
async def get_notification_preferences(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get notification preferences for the current user.
    """
    # In a full implementation, this would fetch from a NotificationPreferences model
    # For now, return default preferences
    
    return NotificationPreferences(
        user_id=current_user.id,
        push_enabled=True,
        sms_enabled=True,
        email_enabled=True,
        order_updates_push=True,
        order_updates_sms=False,
        promotional_push=True,
        promotional_sms=False,
        promotional_email=True,
        low_stock_push=True,
        settlement_push=True,
        quiet_hours_start=None,
        quiet_hours_end=None,
    )


@router.get("/notifications/stats")
async def get_notification_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get notification statistics for the current user.
    """
    notification_service = NotificationService(db)
    
    stats = await notification_service.get_notification_stats(
        user_id=current_user.id,
    )
    
    return stats
