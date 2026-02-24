"""
WebSocket utilities for Opent hyperlocal marketplace.

Provides:
- JWT authentication for WebSocket connections
- Message formatting helpers
- Connection state management
- Rate limiting
"""

import time
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from uuid import UUID

from fastapi import WebSocket, WebSocketException, status
from jose import JWTError, jwt

from app.core.config import settings


class WebSocketAuth:
    """JWT authentication handler for WebSocket connections."""
    
    @staticmethod
    async def authenticate(websocket: WebSocket) -> Optional[Dict[str, Any]]:
        """
        Authenticate WebSocket connection using JWT token.
        
        Token can be provided via:
        - Query parameter: ?token=<jwt>
        - Header: Authorization: Bearer <jwt>
        
        Args:
            websocket: The WebSocket connection
            
        Returns:
            Decoded token payload or None if authentication fails
        """
        token = None
        
        # Try to get token from query params
        token = websocket.query_params.get("token")
        
        # If not in query params, try headers
        if not token:
            auth_header = websocket.headers.get("authorization", "")
            if auth_header.lower().startswith("bearer "):
                token = auth_header[7:]
        
        if not token:
            return None
        
        try:
            # Decode and validate token
            payload = jwt.decode(
                token, 
                settings.SECRET_KEY, 
                algorithms=[settings.ALGORITHM]
            )
            
            # Validate token type
            token_type = payload.get("type")
            if token_type != "access":
                return None
            
            # Check expiration
            exp = payload.get("exp")
            if exp and datetime.utcnow().timestamp() > exp:
                return None
            
            return payload
            
        except JWTError:
            return None
    
    @staticmethod
    def get_user_id_from_payload(payload: Optional[Dict[str, Any]]) -> Optional[str]:
        """Extract user ID from token payload."""
        if not payload:
            return None
        return payload.get("sub")
    
    @staticmethod
    def get_user_role_from_payload(payload: Optional[Dict[str, Any]]) -> str:
        """Extract user role from token payload."""
        if not payload:
            return "anonymous"
        return payload.get("role", "customer")


class WebSocketMessage:
    """Helper class for formatting WebSocket messages."""
    
    def __init__(
        self,
        event: str,
        data: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
        message_id: Optional[str] = None,
    ):
        self.event = event
        self.data = data or {}
        self.error = error
        self.message_id = message_id
        self.timestamp = datetime.utcnow().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary for JSON serialization."""
        result = {
            "event": self.event,
            "timestamp": self.timestamp,
            "data": self.data,
        }
        
        if self.error:
            result["error"] = self.error
        
        if self.message_id:
            result["message_id"] = self.message_id
        
        return result
    
    @classmethod
    def success(
        cls,
        event: str,
        data: Optional[Dict[str, Any]] = None,
        message_id: Optional[str] = None,
    ) -> "WebSocketMessage":
        """Create a success message."""
        return cls(event=event, data=data, message_id=message_id)
    
    @classmethod
    def error(
        cls,
        event: str,
        error_message: str,
        data: Optional[Dict[str, Any]] = None,
        message_id: Optional[str] = None,
    ) -> "WebSocketMessage":
        """Create an error message."""
        return cls(
            event=event,
            data=data,
            error=error_message,
            message_id=message_id,
        )
    
    @classmethod
    def ping(cls) -> "WebSocketMessage":
        """Create a ping message."""
        return cls(event="ping", data={"type": "ping"})
    
    @classmethod
    def pong(cls) -> "WebSocketMessage":
        """Create a pong message."""
        return cls(event="pong", data={"type": "pong"})


class RateLimiter:
    """Rate limiter for WebSocket connections."""
    
    def __init__(self, max_messages: int = 60, window_seconds: int = 60):
        """
        Initialize rate limiter.
        
        Args:
            max_messages: Maximum messages allowed in the window
            window_seconds: Time window in seconds
        """
        self.max_messages = max_messages
        self.window_seconds = window_seconds
        self.messages: List[float] = []
    
    def check_limit(self) -> bool:
        """
        Check if the current request is within rate limits.
        
        Returns:
            True if within limits, False if exceeded
        """
        now = time.time()
        
        # Remove messages outside the window
        cutoff = now - self.window_seconds
        self.messages = [t for t in self.messages if t > cutoff]
        
        # Check if we're over the limit
        if len(self.messages) >= self.max_messages:
            return False
        
        # Record this message
        self.messages.append(now)
        return True
    
    def get_remaining(self) -> int:
        """Get remaining messages allowed in current window."""
        now = time.time()
        cutoff = now - self.window_seconds
        self.messages = [t for t in self.messages if t > cutoff]
        return max(0, self.max_messages - len(self.messages))
    
    def get_reset_time(self) -> float:
        """Get timestamp when the rate limit resets."""
        if not self.messages:
            return time.time()
        return min(self.messages) + self.window_seconds


class ConnectionState:
    """Manages connection state for WebSocket clients."""
    
    def __init__(self):
        self.subscriptions: set = set()
        self.last_activity: datetime = datetime.utcnow()
        self.metadata: Dict[str, Any] = {}
    
    def update_activity(self):
        """Update last activity timestamp."""
        self.last_activity = datetime.utcnow()
    
    def add_subscription(self, channel: str):
        """Add a channel subscription."""
        self.subscriptions.add(channel)
        self.update_activity()
    
    def remove_subscription(self, channel: str):
        """Remove a channel subscription."""
        self.subscriptions.discard(channel)
        self.update_activity()
    
    def is_inactive(self, timeout_seconds: int = 300) -> bool:
        """Check if connection has been inactive for too long."""
        inactive_time = datetime.utcnow() - self.last_activity
        return inactive_time.total_seconds() > timeout_seconds
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary."""
        return {
            "subscriptions": list(self.subscriptions),
            "last_activity": self.last_activity.isoformat(),
            "metadata": self.metadata,
        }


class WebSocketValidator:
    """Validates incoming WebSocket messages."""
    
    @staticmethod
    def validate_message(data: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """
        Validate incoming message format.
        
        Args:
            data: Parsed JSON message
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(data, dict):
            return False, "Message must be a JSON object"
        
        if "event" not in data:
            return False, "Message must contain 'event' field"
        
        if not isinstance(data["event"], str):
            return False, "'event' must be a string"
        
        # Validate event name format
        event = data["event"]
        if not event or len(event) > 50:
            return False, "Invalid event name length"
        
        # Check for valid characters in event name
        if not all(c.isalnum() or c in "_-" for c in event):
            return False, "Invalid characters in event name"
        
        return True, None
    
    @staticmethod
    def validate_location_update(data: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """
        Validate location update message.
        
        Args:
            data: Message data
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        location = data.get("location", {})
        
        if not isinstance(location, dict):
            return False, "Location must be an object"
        
        if "latitude" not in location or "longitude" not in location:
            return False, "Location must contain latitude and longitude"
        
        try:
            lat = float(location["latitude"])
            lng = float(location["longitude"])
            
            if not (-90 <= lat <= 90):
                return False, "Latitude must be between -90 and 90"
            
            if not (-180 <= lng <= 180):
                return False, "Longitude must be between -180 and 180"
            
        except (ValueError, TypeError):
            return False, "Invalid latitude or longitude format"
        
        return True, None
    
    @staticmethod
    def validate_subscription_request(data: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """
        Validate subscription request message.
        
        Args:
            data: Message data
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        channel = data.get("channel")
        
        if not channel:
            return False, "Channel is required"
        
        if not isinstance(channel, str):
            return False, "Channel must be a string"
        
        # Validate channel format (e.g., "order:uuid", "vendor:uuid")
        parts = channel.split(":")
        if len(parts) != 2:
            return False, "Invalid channel format. Expected 'type:id'"
        
        channel_type, channel_id = parts
        
        valid_types = ["order", "vendor", "delivery", "user"]
        if channel_type not in valid_types:
            return False, f"Invalid channel type. Must be one of: {', '.join(valid_types)}"
        
        # Validate UUID format
        try:
            UUID(channel_id)
        except ValueError:
            return False, "Invalid channel ID format"
        
        return True, None


# Common WebSocket events
class WebSocketEvents:
    """Standard WebSocket event names."""
    
    # Connection events
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    ERROR = "error"
    
    # Ping/Pong
    PING = "ping"
    PONG = "pong"
    
    # Subscription events
    SUBSCRIBE = "subscribe"
    UNSUBSCRIBE = "unsubscribe"
    SUBSCRIBED = "subscribed"
    UNSUBSCRIBED = "unsubscribed"
    
    # Order events
    ORDER_STATUS_UPDATE = "order_status_update"
    ORDER_CREATED = "order_created"
    ORDER_CANCELLED = "order_cancelled"
    ORDER_COMPLETED = "order_completed"
    
    # Delivery events
    DELIVERY_LOCATION_UPDATE = "delivery_location_update"
    DELIVERY_ASSIGNED = "delivery_assigned"
    DELIVERY_STARTED = "delivery_started"
    DELIVERY_COMPLETED = "delivery_completed"
    
    # Vendor events
    NEW_ORDER = "new_order"
    VENDOR_STATUS_CHANGE = "vendor_status_change"
    
    # System events
    SYSTEM_MESSAGE = "system_message"
    RATE_LIMIT_WARNING = "rate_limit_warning"
