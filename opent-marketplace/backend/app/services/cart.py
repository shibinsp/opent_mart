"""
Cart service for Opent hyperlocal marketplace.

Handles shopping cart operations including:
- Cart creation and retrieval
- Item management (add, update, remove)
- Cart validation and merging
- Delivery radius checks
"""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any, Tuple
from math import radians, cos, sin, asin, sqrt

from sqlalchemy import select, and_, or_, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.cart import Cart, CartItem
from app.models.product import Product
from app.models.vendor import Vendor
from app.models.address import Address
from app.schemas.cart import (
    CartItemCreate,
    CartItemUpdate,
    CartResponse,
    CartSummary,
    CartValidationResponse,
)


class CartService:
    """Service for cart operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_or_create_cart(self, user_id: uuid.UUID) -> Cart:
        """
        Get existing cart for user or create a new one.
        
        Args:
            user_id: User ID
            
        Returns:
            Cart object
        """
        # Try to get existing cart
        result = await self.db.execute(
            select(Cart)
            .where(Cart.user_id == user_id)
            .options(selectinload(Cart.items).selectinload(CartItem.product))
        )
        cart = result.scalar_one_or_none()
        
        if cart:
            return cart
        
        # Create new cart
        cart = Cart(
            user_id=user_id,
            total_items=0,
            total_amount=Decimal("0.00"),
        )
        self.db.add(cart)
        await self.db.flush()
        
        return cart
    
    async def get_cart_by_id(self, cart_id: uuid.UUID) -> Optional[Cart]:
        """
        Get cart by ID with items loaded.
        
        Args:
            cart_id: Cart ID
            
        Returns:
            Cart object or None
        """
        result = await self.db.execute(
            select(Cart)
            .where(Cart.id == cart_id)
            .options(selectinload(Cart.items).selectinload(CartItem.product))
        )
        return result.scalar_one_or_none()
    
    async def add_item(
        self,
        user_id: uuid.UUID,
        product_id: uuid.UUID,
        quantity: int,
        notes: Optional[str] = None,
    ) -> Tuple[CartItem, Cart]:
        """
        Add an item to the cart.
        
        Args:
            user_id: User ID
            product_id: Product ID
            quantity: Quantity to add
            notes: Optional item notes
            
        Returns:
            Tuple of (CartItem, Cart)
            
        Raises:
            ValueError: If product not found or insufficient stock
        """
        # Get or create cart
        cart = await self.get_or_create_cart(user_id)
        
        # Get product with vendor info
        result = await self.db.execute(
            select(Product)
            .where(Product.id == product_id)
            .options(selectinload(Product.vendor))
        )
        product = result.scalar_one_or_none()
        
        if not product:
            raise ValueError("Product not found")
        
        if not product.is_active:
            raise ValueError("Product is not available")
        
        # Check if item already exists in cart
        result = await self.db.execute(
            select(CartItem)
            .where(
                and_(
                    CartItem.cart_id == cart.id,
                    CartItem.product_id == product_id,
                )
            )
        )
        existing_item = result.scalar_one_or_none()
        
        if existing_item:
            # Update existing item
            new_quantity = existing_item.quantity + quantity
            if new_quantity > product.stock_quantity:
                raise ValueError(
                    f"Insufficient stock. Available: {product.stock_quantity}, "
                    f"Requested: {new_quantity}"
                )
            
            existing_item.quantity = new_quantity
            existing_item.notes = notes if notes is not None else existing_item.notes
            existing_item.total_price = existing_item.calculate_total()
            await self.db.flush()
            
            # Recalculate cart totals
            await self._recalculate_cart_totals(cart)
            
            return existing_item, cart
        
        # Check stock for new item
        if quantity > product.stock_quantity:
            raise ValueError(
                f"Insufficient stock. Available: {product.stock_quantity}, "
                f"Requested: {quantity}"
            )
        
        # Create new cart item
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=product_id,
            product_name=product.name,
            unit_price=product.selling_price,
            quantity=quantity,
            total_price=Decimal(quantity) * product.selling_price,
            notes=notes,
        )
        self.db.add(cart_item)
        await self.db.flush()
        
        # Recalculate cart totals
        await self._recalculate_cart_totals(cart)
        
        return cart_item, cart
    
    async def update_item(
        self,
        cart_item_id: uuid.UUID,
        quantity: Optional[int] = None,
        notes: Optional[str] = None,
    ) -> Tuple[CartItem, Cart]:
        """
        Update a cart item.
        
        Args:
            cart_item_id: Cart item ID
            quantity: New quantity (optional)
            notes: New notes (optional)
            
        Returns:
            Tuple of (CartItem, Cart)
            
        Raises:
            ValueError: If cart item not found or insufficient stock
        """
        # Get cart item with product
        result = await self.db.execute(
            select(CartItem)
            .where(CartItem.id == cart_item_id)
            .options(selectinload(CartItem.product), selectinload(CartItem.cart))
        )
        cart_item = result.scalar_one_or_none()
        
        if not cart_item:
            raise ValueError("Cart item not found")
        
        # Update quantity if provided
        if quantity is not None:
            if quantity < 1:
                raise ValueError("Quantity must be at least 1")
            
            if quantity > cart_item.product.stock_quantity:
                raise ValueError(
                    f"Insufficient stock. Available: {cart_item.product.stock_quantity}, "
                    f"Requested: {quantity}"
                )
            
            cart_item.quantity = quantity
            cart_item.total_price = cart_item.calculate_total()
        
        # Update notes if provided
        if notes is not None:
            cart_item.notes = notes
        
        await self.db.flush()
        
        # Recalculate cart totals
        await self._recalculate_cart_totals(cart_item.cart)
        
        return cart_item, cart_item.cart
    
    async def remove_item(self, cart_item_id: uuid.UUID) -> Cart:
        """
        Remove an item from the cart.
        
        Args:
            cart_item_id: Cart item ID
            
        Returns:
            Updated Cart object
            
        Raises:
            ValueError: If cart item not found
        """
        # Get cart item with cart
        result = await self.db.execute(
            select(CartItem)
            .where(CartItem.id == cart_item_id)
            .options(selectinload(CartItem.cart))
        )
        cart_item = result.scalar_one_or_none()
        
        if not cart_item:
            raise ValueError("Cart item not found")
        
        cart = cart_item.cart
        
        # Delete the item
        await self.db.delete(cart_item)
        await self.db.flush()
        
        # Recalculate cart totals
        await self._recalculate_cart_totals(cart)
        
        return cart
    
    async def clear_cart(self, user_id: uuid.UUID) -> Cart:
        """
        Clear all items from user's cart.
        
        Args:
            user_id: User ID
            
        Returns:
            Empty Cart object
        """
        cart = await self.get_or_create_cart(user_id)
        
        # Delete all items
        await self.db.execute(
            delete(CartItem).where(CartItem.cart_id == cart.id)
        )
        await self.db.flush()
        
        # Reset cart totals
        cart.total_items = 0
        cart.total_amount = Decimal("0.00")
        
        return cart
    
    async def get_cart_summary(self, user_id: uuid.UUID) -> Dict[str, Any]:
        """
        Get cart summary with totals.
        
        Args:
            user_id: User ID
            
        Returns:
            Dictionary with cart summary
        """
        cart = await self.get_or_create_cart(user_id)
        
        # Refresh to get latest items
        result = await self.db.execute(
            select(Cart)
            .where(Cart.id == cart.id)
            .options(selectinload(Cart.items).selectinload(CartItem.product))
        )
        cart = result.scalar_one()
        
        # Group items by vendor
        vendor_groups: Dict[uuid.UUID, Dict[str, Any]] = {}
        
        for item in cart.items:
            vendor_id = item.product.vendor_id
            if vendor_id not in vendor_groups:
                vendor_groups[vendor_id] = {
                    "vendor_id": vendor_id,
                    "vendor_name": item.product.vendor.business_name if item.product.vendor else "Unknown",
                    "items": [],
                    "subtotal": Decimal("0.00"),
                }
            
            vendor_groups[vendor_id]["items"].append(item)
            vendor_groups[vendor_id]["subtotal"] += item.total_price
        
        return {
            "cart": cart,
            "total_items": len(cart.items),
            "total_quantity": sum(item.quantity for item in cart.items),
            "subtotal": cart.total_amount,
            "vendor_groups": list(vendor_groups.values()),
        }
    
    async def validate_cart(
        self,
        user_id: uuid.UUID,
        address_id: uuid.UUID,
    ) -> CartValidationResponse:
        """
        Validate cart for checkout.
        
        Checks:
        - All items have sufficient stock
        - All vendors deliver to the address
        - Cart is not empty
        
        Args:
            user_id: User ID
            address_id: Delivery address ID
            
        Returns:
            CartValidationResponse
        """
        cart = await self.get_or_create_cart(user_id)
        
        # Get address
        result = await self.db.execute(
            select(Address).where(Address.id == address_id)
        )
        address = result.scalar_one_or_none()
        
        if not address:
            return CartValidationResponse(
                is_valid=False,
                items=[],
                total_errors=1,
                can_checkout=False,
            )
        
        # Refresh cart with items
        result = await self.db.execute(
            select(Cart)
            .where(Cart.id == cart.id)
            .options(selectinload(Cart.items).selectinload(CartItem.product).selectinload(Product.vendor))
        )
        cart = result.scalar_one()
        
        if not cart.items:
            return CartValidationResponse(
                is_valid=False,
                items=[],
                total_errors=1,
                can_checkout=False,
            )
        
        items_validation = []
        total_errors = 0
        
        for item in cart.items:
            errors = []
            is_valid = True
            
            # Check product availability
            if not item.product.is_active:
                errors.append("Product is no longer available")
                is_valid = False
            
            # Check stock
            if item.quantity > item.product.stock_quantity:
                errors.append(
                    f"Insufficient stock. Available: {item.product.stock_quantity}"
                )
                is_valid = False
            
            # Check delivery radius
            if address.latitude and address.longitude:
                distance = self._calculate_distance(
                    float(item.product.vendor.latitude),
                    float(item.product.vendor.longitude),
                    float(address.latitude),
                    float(address.longitude),
                )
                if distance > float(item.product.vendor.delivery_radius_km):
                    errors.append(
                        f"Outside delivery radius ({distance:.1f} km, max: {item.product.vendor.delivery_radius_km} km)"
                    )
                    is_valid = False
            
            if not is_valid:
                total_errors += 1
            
            items_validation.append({
                "item_id": str(item.id),
                "product_id": str(item.product_id),
                "product_name": item.product_name,
                "is_valid": is_valid,
                "errors": errors,
            })
        
        return CartValidationResponse(
            is_valid=total_errors == 0,
            items=items_validation,
            total_errors=total_errors,
            can_checkout=total_errors == 0,
        )
    
    async def merge_carts(
        self,
        guest_cart_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> Cart:
        """
        Merge guest cart into user's cart on login.
        
        Args:
            guest_cart_id: Guest cart ID
            user_id: User ID to merge into
            
        Returns:
            Merged Cart object
        """
        # Get guest cart
        guest_cart = await self.get_cart_by_id(guest_cart_id)
        if not guest_cart or not guest_cart.items:
            # No guest cart or empty, just return user's cart
            return await self.get_or_create_cart(user_id)
        
        # Get user's cart
        user_cart = await self.get_or_create_cart(user_id)
        
        # Get existing product IDs in user's cart
        result = await self.db.execute(
            select(CartItem.product_id, CartItem)
            .where(CartItem.cart_id == user_cart.id)
        )
        existing_items = {row[0]: row[1] for row in result.all()}
        
        # Merge items
        for guest_item in guest_cart.items:
            if guest_item.product_id in existing_items:
                # Update quantity
                existing_item = existing_items[guest_item.product_id]
                new_quantity = existing_item.quantity + guest_item.quantity
                
                # Cap at available stock
                if guest_item.product:
                    new_quantity = min(new_quantity, guest_item.product.stock_quantity)
                
                existing_item.quantity = new_quantity
                existing_item.total_price = existing_item.calculate_total()
            else:
                # Create new item in user's cart
                new_item = CartItem(
                    cart_id=user_cart.id,
                    product_id=guest_item.product_id,
                    product_name=guest_item.product_name,
                    unit_price=guest_item.unit_price,
                    quantity=guest_item.quantity,
                    total_price=guest_item.total_price,
                    notes=guest_item.notes,
                )
                self.db.add(new_item)
        
        # Delete guest cart
        await self.db.delete(guest_cart)
        await self.db.flush()
        
        # Recalculate totals
        await self._recalculate_cart_totals(user_cart)
        
        return user_cart
    
    async def _recalculate_cart_totals(self, cart: Cart) -> None:
        """
        Recalculate cart totals from items.
        
        Args:
            cart: Cart object to update
        """
        # Refresh items
        result = await self.db.execute(
            select(CartItem).where(CartItem.cart_id == cart.id)
        )
        items = result.scalars().all()
        
        cart.total_items = sum(item.quantity for item in items)
        cart.total_amount = sum(item.total_price for item in items)
        cart.updated_at = datetime.utcnow()
        
        await self.db.flush()
    
    @staticmethod
    def _calculate_distance(
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float,
    ) -> float:
        """
        Calculate the great circle distance between two points on Earth.
        
        Args:
            lat1: Latitude of point 1
            lon1: Longitude of point 1
            lat2: Latitude of point 2
            lon2: Longitude of point 2
            
        Returns:
            Distance in kilometers
        """
        # Convert decimal degrees to radians
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        
        # Haversine formula
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
        c = 2 * asin(sqrt(a))
        
        # Radius of Earth in kilometers
        r = 6371
        
        return c * r
