"""
WebSocket manager for Opent hyperlocal marketplace.

Handles real-time communication for:
- Order status updates
- Delivery location tracking
- Vendor notifications
- Customer notifications
"""

import json
import asyncio
from typing import Dict, List, Optional, Set
from datetime import datetime
from uuid import UUID

from fastapi import WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.websocket import WebSocketAuth, WebSocketMessage, RateLimiter
from app.models.order import Order, OrderStatus


class ConnectionManager:
    """
    WebSocket connection manager for handling multiple connections.
    
    Manages:
    - User connections (customers, vendors, delivery staff)
    - Order-specific subscriptions
    - Vendor dashboard connections
    - Delivery tracking connections
    """
    
    def __init__(self):
        # Active connections: user_id -> Set[WebSocket]
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        
        # Order subscriptions: order_id -> Set[user_id]
        self.order_subscriptions: Dict[str, Set[str]] = {}
        
        # Vendor connections: vendor_id -> Set[WebSocket]
        self.vendor_connections: Dict[str, Set[WebSocket]] = {}
        
        # Delivery connections: delivery_id -> WebSocket
        self.delivery_connections: Dict[str, WebSocket] = {}
        
        # Rate limiters per connection
        self.rate_limiters: Dict[WebSocket, RateLimiter] = {}
        
        # Connection metadata: WebSocket -> {user_id, role, connected_at}
        self.connection_metadata: Dict[WebSocket, Dict] = {}
    
    async def connect(
        self, 
        websocket: WebSocket, 
        user_id: str,
        role: str = "customer",
        metadata: Optional[Dict] = None
    ) -> bool:
        """
        Accept and register a new WebSocket connection.
        
        Args:
            websocket: The WebSocket connection
            user_id: User ID for the connection
            role: User role (customer, vendor, delivery, admin)
            metadata: Additional connection metadata
            
        Returns:
            True if connection was accepted
        """
        await websocket.accept()
        
        # Initialize rate limiter for this connection
        self.rate_limiters[websocket] = RateLimiter(max_messages=60, window_seconds=60)
        
        # Store connection metadata
        self.connection_metadata[websocket] = {
            "user_id": user_id,
            "role": role,
            "connected_at": datetime.utcnow().isoformat(),
            "metadata": metadata or {},
        }
        
        # Add to user connections
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        self.active_connections[user_id].add(websocket)
        
        # Send connection confirmation
        await self.send_personal_message(
            WebSocketMessage.success(
                event="connected",
                data={
                    "user_id": user_id,
                    "role": role,
                    "connected_at": datetime.utcnow().isoformat(),
                }
            ),
            user_id
        )
        
        return True
    
    async def disconnect(self, websocket: WebSocket) -> None:
        """
        Remove and cleanup a WebSocket connection.
        
        Args:
            websocket: The WebSocket connection to remove
        """
        # Get connection metadata
        metadata = self.connection_metadata.get(websocket)
        if not metadata:
            return
        
        user_id = metadata["user_id"]
        role = metadata["role"]
        
        # Remove from user connections
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        
        # Remove from vendor connections
        if role == "vendor" and "vendor_id" in metadata.get("metadata", {}):
            vendor_id = metadata["metadata"]["vendor_id"]
            if vendor_id in self.vendor_connections:
                self.vendor_connections[vendor_id].discard(websocket)
                if not self.vendor_connections[vendor_id]:
                    del self.vendor_connections[vendor_id]
        
        # Remove from delivery connections
        if role == "delivery":
            delivery_id = metadata.get("metadata", {}).get("delivery_id")
            if delivery_id and delivery_id in self.delivery_connections:
                if self.delivery_connections[delivery_id] == websocket:
                    del self.delivery_connections[delivery_id]
        
        # Unsubscribe from all orders
        for order_id, subscribers in list(self.order_subscriptions.items()):
            subscribers.discard(user_id)
            if not subscribers:
                del self.order_subscriptions[order_id]
        
        # Cleanup rate limiter and metadata
        self.rate_limiters.pop(websocket, None)
        self.connection_metadata.pop(websocket, None)
    
    async def send_personal_message(self, message: WebSocketMessage, user_id: str) -> bool:
        """
        Send a message to a specific user.
        
        Args:
            message: The message to send
            user_id: Target user ID
            
        Returns:
            True if message was sent to at least one connection
        """
        if user_id not in self.active_connections:
            return False
        
        sent = False
        disconnected = []
        
        for websocket in list(self.active_connections[user_id]):
            try:
                await websocket.send_json(message.to_dict())
                sent = True
            except Exception:
                disconnected.append(websocket)
        
        # Cleanup disconnected sockets
        for websocket in disconnected:
            await self.disconnect(websocket)
        
        return sent
    
    async def broadcast(self, message: WebSocketMessage) -> int:
        """
        Broadcast a message to all connected clients.
        
        Args:
            message: The message to broadcast
            
        Returns:
            Number of clients that received the message
        """
        count = 0
        disconnected = []
        
        for user_id, connections in list(self.active_connections.items()):
            for websocket in list(connections):
                try:
                    await websocket.send_json(message.to_dict())
                    count += 1
                except Exception:
                    disconnected.append(websocket)
        
        # Cleanup disconnected sockets
        for websocket in disconnected:
            await self.disconnect(websocket)
        
        return count
    
    async def broadcast_to_vendor(self, vendor_id: str, message: WebSocketMessage) -> int:
        """
        Broadcast a message to all connections of a specific vendor.
        
        Args:
            vendor_id: Target vendor ID
            message: The message to broadcast
            
        Returns:
            Number of connections that received the message
        """
        if vendor_id not in self.vendor_connections:
            return 0
        
        count = 0
        disconnected = []
        
        for websocket in list(self.vendor_connections[vendor_id]):
            try:
                await websocket.send_json(message.to_dict())
                count += 1
            except Exception:
                disconnected.append(websocket)
        
        # Cleanup disconnected sockets
        for websocket in disconnected:
            await self.disconnect(websocket)
        
        return count
    
    async def broadcast_to_delivery(self, delivery_id: str, message: WebSocketMessage) -> bool:
        """
        Send a message to a specific delivery person.
        
        Args:
            delivery_id: Target delivery person ID
            message: The message to send
            
        Returns:
            True if message was sent
        """
        if delivery_id not in self.delivery_connections:
            return False
        
        websocket = self.delivery_connections[delivery_id]
        
        try:
            await websocket.send_json(message.to_dict())
            return True
        except Exception:
            await self.disconnect(websocket)
            return False
    
    async def subscribe_to_order(self, user_id: str, order_id: str) -> bool:
        """
        Subscribe a user to order updates.
        
        Args:
            user_id: User ID to subscribe
            order_id: Order ID to subscribe to
            
        Returns:
            True if subscription was successful
        """
        if order_id not in self.order_subscriptions:
            self.order_subscriptions[order_id] = set()
        
        self.order_subscriptions[order_id].add(user_id)
        
        # Send confirmation
        await self.send_personal_message(
            WebSocketMessage.success(
                event="order_subscribed",
                data={"order_id": order_id}
            ),
            user_id
        )
        
        return True
    
    async def unsubscribe_from_order(self, user_id: str, order_id: str) -> bool:
        """
        Unsubscribe a user from order updates.
        
        Args:
            user_id: User ID to unsubscribe
            order_id: Order ID to unsubscribe from
            
        Returns:
            True if unsubscription was successful
        """
        if order_id in self.order_subscriptions:
            self.order_subscriptions[order_id].discard(user_id)
            
            if not self.order_subscriptions[order_id]:
                del self.order_subscriptions[order_id]
        
        # Send confirmation
        await self.send_personal_message(
            WebSocketMessage.success(
                event="order_unsubscribed",
                data={"order_id": order_id}
            ),
            user_id
        )
        
        return True
    
    async def broadcast_to_order_subscribers(
        self, 
        order_id: str, 
        message: WebSocketMessage,
        exclude_user_id: Optional[str] = None
    ) -> int:
        """
        Broadcast a message to all subscribers of an order.
        
        Args:
            order_id: Order ID
            message: The message to broadcast
            exclude_user_id: Optional user ID to exclude
            
        Returns:
            Number of clients that received the message
        """
        if order_id not in self.order_subscriptions:
            return 0
        
        count = 0
        for user_id in self.order_subscriptions[order_id]:
            if exclude_user_id and user_id == exclude_user_id:
                continue
            
            if await self.send_personal_message(message, user_id):
                count += 1
        
        return count
    
    def register_vendor_connection(self, websocket: WebSocket, vendor_id: str) -> None:
        """Register a WebSocket as a vendor dashboard connection."""
        if vendor_id not in self.vendor_connections:
            self.vendor_connections[vendor_id] = set()
        self.vendor_connections[vendor_id].add(websocket)
        
        # Update metadata
        if websocket in self.connection_metadata:
            self.connection_metadata[websocket]["metadata"]["vendor_id"] = vendor_id
    
    def register_delivery_connection(self, websocket: WebSocket, delivery_id: str) -> None:
        """Register a WebSocket as a delivery tracking connection."""
        self.delivery_connections[delivery_id] = websocket
        
        # Update metadata
        if websocket in self.connection_metadata:
            self.connection_metadata[websocket]["metadata"]["delivery_id"] = delivery_id
    
    def check_rate_limit(self, websocket: WebSocket) -> bool:
        """Check if the connection has exceeded rate limits."""
        if websocket not in self.rate_limiters:
            return True
        return self.rate_limiters[websocket].check_limit()
    
    def get_connection_stats(self) -> Dict:
        """Get statistics about current connections."""
        return {
            "total_users": len(self.active_connections),
            "total_connections": sum(len(conns) for conns in self.active_connections.values()),
            "vendor_connections": len(self.vendor_connections),
            "delivery_connections": len(self.delivery_connections),
            "order_subscriptions": {
                order_id: len(subscribers) 
                for order_id, subscribers in self.order_subscriptions.items()
            },
        }


# Global connection manager instance
manager = ConnectionManager()


async def handle_order_updates(
    order_id: str,
    status: str,
    additional_data: Optional[Dict] = None
) -> int:
    """
    Broadcast order status updates to all subscribers.
    
    Args:
        order_id: Order ID
        status: New order status
        additional_data: Additional data to include in the message
        
    Returns:
        Number of clients that received the update
    """
    data = {
        "order_id": order_id,
        "status": status,
        "timestamp": datetime.utcnow().isoformat(),
    }
    
    if additional_data:
        data.update(additional_data)
    
    message = WebSocketMessage.success(
        event="order_status_update",
        data=data
    )
    
    return await manager.broadcast_to_order_subscribers(order_id, message)


async def handle_location_updates(
    delivery_id: str,
    order_id: str,
    latitude: float,
    longitude: float,
    additional_data: Optional[Dict] = None
) -> bool:
    """
    Broadcast delivery location updates to order subscribers.
    
    Args:
        delivery_id: Delivery person ID
        order_id: Order ID being delivered
        latitude: Current latitude
        longitude: Current longitude
        additional_data: Additional data (speed, heading, accuracy, etc.)
        
    Returns:
        True if update was broadcast successfully
    """
    data = {
        "delivery_id": delivery_id,
        "order_id": order_id,
        "location": {
            "latitude": latitude,
            "longitude": longitude,
            "timestamp": datetime.utcnow().isoformat(),
        }
    }
    
    if additional_data:
        data["location"].update(additional_data)
    
    message = WebSocketMessage.success(
        event="delivery_location_update",
        data=data
    )
    
    # Broadcast to order subscribers
    await manager.broadcast_to_order_subscribers(order_id, message)
    
    return True


async def notify_vendor_new_order(
    vendor_id: str,
    order_data: Dict
) -> int:
    """
    Notify vendor of a new order.
    
    Args:
        vendor_id: Vendor ID
        order_data: Order details
        
    Returns:
        Number of vendor connections notified
    """
    message = WebSocketMessage.success(
        event="new_order",
        data={
            "order": order_data,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )
    
    return await manager.broadcast_to_vendor(vendor_id, message)


async def notify_delivery_assignment(
    delivery_id: str,
    order_data: Dict
) -> bool:
    """
    Notify delivery person of a new assignment.
    
    Args:
        delivery_id: Delivery person ID
        order_data: Order details
        
    Returns:
        True if notification was sent
    """
    message = WebSocketMessage.success(
        event="delivery_assignment",
        data={
            "order": order_data,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )
    
    return await manager.broadcast_to_delivery(delivery_id, message)


async def broadcast_system_message(
    message_text: str,
    message_type: str = "info",
    target_role: Optional[str] = None
) -> int:
    """
    Broadcast a system message to all or specific role users.
    
    Args:
        message_text: Message text
        message_type: Message type (info, warning, error)
        target_role: Optional target role filter
        
    Returns:
        Number of clients that received the message
    """
    message = WebSocketMessage.success(
        event="system_message",
        data={
            "type": message_type,
            "message": message_text,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )
    
    if target_role:
        count = 0
        for websocket, metadata in manager.connection_metadata.items():
            if metadata.get("role") == target_role:
                try:
                    await websocket.send_json(message.to_dict())
                    count += 1
                except Exception:
                    pass
        return count
    else:
        return await manager.broadcast(message)
