"""
WebSocket endpoints for Opent hyperlocal marketplace.

Provides real-time communication for:
- General user connections
- Order-specific updates
- Vendor dashboard updates
- Delivery tracking
"""

import json
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.websocket import (
    WebSocketAuth, 
    WebSocketMessage, 
    WebSocketValidator,
    WebSocketEvents,
)
from app.services.websocket import manager, handle_order_updates, handle_location_updates
from app.db.base import get_db
from app.services.order import OrderService
from app.services.vendor import VendorService
from app.services.delivery import DeliveryService

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    db: AsyncSession = Depends(get_db),
):
    """
    Main WebSocket endpoint for general user connections.
    
    Connection requires valid JWT token via query param or header.
    
    Query Parameters:
        - token: JWT access token (optional if provided in header)
    
    Events:
        - subscribe: Subscribe to a channel
        - unsubscribe: Unsubscribe from a channel
        - ping: Keep-alive ping
    """
    # Authenticate connection
    payload = await WebSocketAuth.authenticate(websocket)
    
    if not payload:
        await websocket.accept()
        await websocket.send_json(
            WebSocketMessage.error(
                event="connection_error",
                error_message="Authentication required"
            ).to_dict()
        )
        await websocket.close(code=4001, reason="Authentication required")
        return
    
    user_id = WebSocketAuth.get_user_id_from_payload(payload)
    role = WebSocketAuth.get_user_role_from_payload(payload)
    
    if not user_id:
        await websocket.accept()
        await websocket.send_json(
            WebSocketMessage.error(
                event="connection_error",
                error_message="Invalid user ID"
            ).to_dict()
        )
        await websocket.close(code=4001, reason="Invalid user ID")
        return
    
    # Register connection
    await manager.connect(websocket, user_id, role)
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            
            # Check rate limit
            if not manager.check_rate_limit(websocket):
                await websocket.send_json(
                    WebSocketMessage.error(
                        event=WebSocketEvents.RATE_LIMIT_WARNING,
                        error_message="Rate limit exceeded. Please slow down."
                    ).to_dict()
                )
                continue
            
            # Parse message
            try:
                message = json.loads(data)
            except json.JSONDecodeError:
                await websocket.send_json(
                    WebSocketMessage.error(
                        event="parse_error",
                        error_message="Invalid JSON"
                    ).to_dict()
                )
                continue
            
            # Validate message
            is_valid, error = WebSocketValidator.validate_message(message)
            if not is_valid:
                await websocket.send_json(
                    WebSocketMessage.error(
                        event="validation_error",
                        error_message=error
                    ).to_dict()
                )
                continue
            
            event = message.get("event")
            message_data = message.get("data", {})
            
            # Handle events
            if event == WebSocketEvents.PING:
                await websocket.send_json(WebSocketMessage.pong().to_dict())
            
            elif event == WebSocketEvents.SUBSCRIBE:
                await _handle_subscribe(websocket, user_id, message_data)
            
            elif event == WebSocketEvents.UNSUBSCRIBE:
                await _handle_unsubscribe(websocket, user_id, message_data)
            
            else:
                await websocket.send_json(
                    WebSocketMessage.error(
                        event="unknown_event",
                        error_message=f"Unknown event: {event}"
                    ).to_dict()
                )
    
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
    except Exception as e:
        await manager.disconnect(websocket)


@router.websocket("/ws/orders/{order_id}")
async def order_websocket_endpoint(
    websocket: WebSocket,
    order_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    WebSocket endpoint for order-specific updates.
    
    Automatically subscribes to order updates on connection.
    
    Path Parameters:
        - order_id: Order UUID
    
    Query Parameters:
        - token: JWT access token
    
    Events Received:
        - ping: Keep-alive
    
    Events Sent:
        - order_status_update: When order status changes
        - delivery_location_update: When delivery location updates
    """
    # Authenticate connection
    payload = await WebSocketAuth.authenticate(websocket)
    
    if not payload:
        await websocket.accept()
        await websocket.close(code=4001, reason="Authentication required")
        return
    
    user_id = WebSocketAuth.get_user_id_from_payload(payload)
    
    if not user_id:
        await websocket.accept()
        await websocket.close(code=4001, reason="Invalid user ID")
        return
    
    # Validate order exists and user has access
    order_service = OrderService(db)
    try:
        order_uuid = UUID(order_id)
        order = await order_service.get_order_by_id(order_uuid)
        
        if not order:
            await websocket.accept()
            await websocket.close(code=4004, reason="Order not found")
            return
        
        # Check authorization (customer, vendor, or delivery person)
        if (order.customer_id != UUID(user_id) and 
            order.vendor_id != UUID(user_id) and 
            order.delivery_person_id != UUID(user_id)):
            await websocket.accept()
            await websocket.close(code=4003, reason="Not authorized")
            return
        
    except ValueError:
        await websocket.accept()
        await websocket.close(code=4000, reason="Invalid order ID")
        return
    
    # Register connection and subscribe to order
    await manager.connect(websocket, user_id, "customer")
    await manager.subscribe_to_order(user_id, order_id)
    
    try:
        while True:
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                event = message.get("event")
                
                if event == WebSocketEvents.PING:
                    await websocket.send_json(WebSocketMessage.pong().to_dict())
                    
            except json.JSONDecodeError:
                await websocket.send_json(
                    WebSocketMessage.error(
                        event="parse_error",
                        error_message="Invalid JSON"
                    ).to_dict()
                )
    
    except WebSocketDisconnect:
        await manager.unsubscribe_from_order(user_id, order_id)
        await manager.disconnect(websocket)
    except Exception:
        await manager.unsubscribe_from_order(user_id, order_id)
        await manager.disconnect(websocket)


@router.websocket("/ws/vendor/{vendor_id}")
async def vendor_websocket_endpoint(
    websocket: WebSocket,
    vendor_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    WebSocket endpoint for vendor dashboard updates.
    
    Provides real-time updates for:
    - New orders
    - Order status changes
    - Customer notifications
    
    Path Parameters:
        - vendor_id: Vendor UUID
    
    Query Parameters:
        - token: JWT access token
    
    Events Sent:
        - new_order: When a new order is placed
        - order_status_update: When order status changes
        - vendor_stats_update: Periodic stats updates
    """
    # Authenticate connection
    payload = await WebSocketAuth.authenticate(websocket)
    
    if not payload:
        await websocket.accept()
        await websocket.close(code=4001, reason="Authentication required")
        return
    
    user_id = WebSocketAuth.get_user_id_from_payload(payload)
    role = WebSocketAuth.get_user_role_from_payload(payload)
    
    if not user_id:
        await websocket.accept()
        await websocket.close(code=4001, reason="Invalid user ID")
        return
    
    # Validate vendor exists and user owns it
    try:
        vendor_uuid = UUID(vendor_id)
        vendor_service = VendorService(db)
        vendor = await vendor_service.get_vendor_by_id(vendor_uuid)
        
        if not vendor:
            await websocket.accept()
            await websocket.close(code=4004, reason="Vendor not found")
            return
        
        # Check if user owns this vendor or is admin
        if str(vendor.user_id) != user_id and role != "admin":
            await websocket.accept()
            await websocket.close(code=4003, reason="Not authorized")
            return
        
    except ValueError:
        await websocket.accept()
        await websocket.close(code=4000, reason="Invalid vendor ID")
        return
    
    # Register connection as vendor connection
    await manager.connect(websocket, user_id, "vendor", {"vendor_id": vendor_id})
    manager.register_vendor_connection(websocket, vendor_id)
    
    # Send initial stats
    try:
        vendor_service = VendorService(db)
        stats = await vendor_service.get_vendor_stats(vendor_uuid)
        await websocket.send_json(
            WebSocketMessage.success(
                event="vendor_connected",
                data={
                    "vendor_id": vendor_id,
                    "stats": stats,
                }
            ).to_dict()
        )
    except Exception:
        pass
    
    try:
        while True:
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                event = message.get("event")
                message_data = message.get("data", {})
                
                if event == WebSocketEvents.PING:
                    await websocket.send_json(WebSocketMessage.pong().to_dict())
                
                elif event == "update_online_status":
                    # Handle vendor online status update
                    is_online = message_data.get("is_online", False)
                    await vendor_service.update_online_status(vendor_uuid, is_online)
                    await websocket.send_json(
                        WebSocketMessage.success(
                            event="online_status_updated",
                            data={"is_online": is_online}
                        ).to_dict()
                    )
                    
            except json.JSONDecodeError:
                await websocket.send_json(
                    WebSocketMessage.error(
                        event="parse_error",
                        error_message="Invalid JSON"
                    ).to_dict()
                )
    
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
    except Exception:
        await manager.disconnect(websocket)


@router.websocket("/ws/delivery/{delivery_id}")
async def delivery_websocket_endpoint(
    websocket: WebSocket,
    delivery_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    WebSocket endpoint for delivery person tracking.
    
    Receives location updates from delivery person and broadcasts
to order subscribers.
    
    Path Parameters:
        - delivery_id: Delivery person user UUID
    
    Query Parameters:
        - token: JWT access token
    
    Events Received:
        - location_update: GPS coordinates update
        - ping: Keep-alive
    
    Events Sent:
        - delivery_assignment: New order assignment
        - order_status_update: Order status changes
    """
    # Authenticate connection
    payload = await WebSocketAuth.authenticate(websocket)
    
    if not payload:
        await websocket.accept()
        await websocket.close(code=4001, reason="Authentication required")
        return
    
    user_id = WebSocketAuth.get_user_id_from_payload(payload)
    role = WebSocketAuth.get_user_role_from_payload(payload)
    
    if not user_id:
        await websocket.accept()
        await websocket.close(code=4001, reason="Invalid user ID")
        return
    
    # Validate delivery person
    if str(user_id) != delivery_id and role != "admin":
        await websocket.accept()
        await websocket.close(code=4003, reason="Not authorized")
        return
    
    # Register connection as delivery connection
    await manager.connect(websocket, user_id, "delivery", {"delivery_id": delivery_id})
    manager.register_delivery_connection(websocket, delivery_id)
    
    # Send confirmation
    await websocket.send_json(
        WebSocketMessage.success(
            event="delivery_connected",
            data={"delivery_id": delivery_id}
        ).to_dict()
    )
    
    try:
        while True:
            data = await websocket.receive_text()
            
            # Check rate limit (stricter for location updates)
            if not manager.check_rate_limit(websocket):
                await websocket.send_json(
                    WebSocketMessage.error(
                        event=WebSocketEvents.RATE_LIMIT_WARNING,
                        error_message="Rate limit exceeded"
                    ).to_dict()
                )
                continue
            
            try:
                message = json.loads(data)
                event = message.get("event")
                message_data = message.get("data", {})
                
                if event == WebSocketEvents.PING:
                    await websocket.send_json(WebSocketMessage.pong().to_dict())
                
                elif event == "location_update":
                    # Validate location data
                    is_valid, error = WebSocketValidator.validate_location_update(message_data)
                    if not is_valid:
                        await websocket.send_json(
                            WebSocketMessage.error(
                                event="validation_error",
                                error_message=error
                            ).to_dict()
                        )
                        continue
                    
                    location = message_data.get("location", {})
                    order_id = message_data.get("order_id")
                    
                    if order_id:
                        # Broadcast location to order subscribers
                        await handle_location_updates(
                            delivery_id=delivery_id,
                            order_id=order_id,
                            latitude=location["latitude"],
                            longitude=location["longitude"],
                            additional_data={
                                "accuracy": location.get("accuracy"),
                                "speed": location.get("speed"),
                                "heading": location.get("heading"),
                            }
                        )
                        
                        # Confirm receipt
                        await websocket.send_json(
                            WebSocketMessage.success(
                                event="location_received",
                                data={"order_id": order_id}
                            ).to_dict()
                        )
                
                elif event == "status_update":
                    # Handle delivery status update
                    order_id = message_data.get("order_id")
                    status = message_data.get("status")
                    
                    if order_id and status:
                        await handle_order_updates(
                            order_id=order_id,
                            status=status,
                            additional_data={
                                "updated_by": delivery_id,
                                "role": "delivery",
                            }
                        )
                        
                        await websocket.send_json(
                            WebSocketMessage.success(
                                event="status_update_confirmed",
                                data={"order_id": order_id, "status": status}
                            ).to_dict()
                        )
                        
            except json.JSONDecodeError:
                await websocket.send_json(
                    WebSocketMessage.error(
                        event="parse_error",
                        error_message="Invalid JSON"
                    ).to_dict()
                )
    
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
    except Exception:
        await manager.disconnect(websocket)


async def _handle_subscribe(websocket: WebSocket, user_id: str, data: dict):
    """Handle subscription request."""
    is_valid, error = WebSocketValidator.validate_subscription_request(data)
    
    if not is_valid:
        await websocket.send_json(
            WebSocketMessage.error(
                event="subscription_error",
                error_message=error
            ).to_dict()
        )
        return
    
    channel = data.get("channel")
    channel_parts = channel.split(":")
    channel_type = channel_parts[0]
    channel_id = channel_parts[1]
    
    if channel_type == "order":
        await manager.subscribe_to_order(user_id, channel_id)
    else:
        await websocket.send_json(
            WebSocketMessage.error(
                event="subscription_error",
                error_message=f"Subscription type '{channel_type}' not supported via this endpoint"
            ).to_dict()
        )


async def _handle_unsubscribe(websocket: WebSocket, user_id: str, data: dict):
    """Handle unsubscription request."""
    channel = data.get("channel")
    
    if not channel:
        await websocket.send_json(
            WebSocketMessage.error(
                event="unsubscription_error",
                error_message="Channel is required"
            ).to_dict()
        )
        return
    
    channel_parts = channel.split(":")
    if len(channel_parts) != 2:
        await websocket.send_json(
            WebSocketMessage.error(
                event="unsubscription_error",
                error_message="Invalid channel format"
            ).to_dict()
        )
        return
    
    channel_type, channel_id = channel_parts
    
    if channel_type == "order":
        await manager.unsubscribe_from_order(user_id, channel_id)
    else:
        await websocket.send_json(
            WebSocketMessage.error(
                event="unsubscription_error",
                error_message=f"Unsubscription type '{channel_type}' not supported"
            ).to_dict()
        )
