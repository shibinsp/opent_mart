"""
Cart API endpoints for Opent hyperlocal marketplace.

Handles shopping cart operations:
- Get current cart
- Add/update/remove items
- Clear cart
- Validate cart for checkout
"""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, get_current_user, get_optional_user
from app.models.user import User
from app.schemas.cart import (
    CartItemCreate,
    CartItemUpdate,
    CartResponse,
    CartValidationResponse,
    CartMergeRequest,
)
from app.schemas.common import MessageResponse
from app.services.cart import CartService
from datetime import datetime
from decimal import Decimal

router = APIRouter()


@router.get("/cart", response_model=CartResponse)
async def get_cart(
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get current user's cart.
    
    Returns cart with items grouped by vendor and calculated totals.
    """
    if not current_user:
        # Return empty cart for guest users
        return CartResponse(
            id=uuid.uuid4(),  # Placeholder
            user_id=uuid.uuid4(),  # Placeholder
            session_id=None,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            items=[],
            vendor_groups=[],
            total_items=0,
            total_quantity=0,
            subtotal=Decimal("0.00"),
            delivery_fee=Decimal("0.00"),
            discount=Decimal("0.00"),
            tax=Decimal("0.00"),
            total=Decimal("0.00"),
            savings=Decimal("0.00"),
            is_empty=True,
            has_unavailable_items=False,
        )
    
    cart_service = CartService(db)
    cart_summary = await cart_service.get_cart_summary(current_user.id)
    
    return CartResponse(
        id=cart_summary["cart"].id,
        user_id=current_user.id,
        session_id=None,
        created_at=cart_summary["cart"].created_at,
        updated_at=cart_summary["cart"].updated_at,
        items=[],  # Will be populated from vendor_groups
        vendor_groups=cart_summary.get("vendor_groups", []),
        total_items=cart_summary["total_items"],
        total_quantity=cart_summary["total_quantity"],
        subtotal=cart_summary["subtotal"],
        delivery_fee=Decimal("0.00"),  # Calculate based on vendor config
        discount=Decimal("0.00"),
        tax=Decimal("0.00"),
        total=cart_summary["subtotal"],  # Simplified
        savings=Decimal("0.00"),
        is_empty=cart_summary["total_items"] == 0,
        has_unavailable_items=False,  # Check in validation
    )


@router.post("/cart/items", response_model=CartResponse, status_code=status.HTTP_201_CREATED)
async def add_cart_item(
    item_data: CartItemCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Add an item to the cart.
    
    - **product_id**: Product UUID
    - **quantity**: Quantity to add (1-1000)
    - **notes**: Optional item-specific notes
    """
    cart_service = CartService(db)
    
    try:
        cart_item, cart = await cart_service.add_item(
            user_id=current_user.id,
            product_id=item_data.product_id,
            quantity=item_data.quantity,
            notes=item_data.notes,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    
    # Get updated cart summary
    cart_summary = await cart_service.get_cart_summary(current_user.id)
    
    return CartResponse(
        id=cart.id,
        user_id=current_user.id,
        session_id=None,
        created_at=cart.created_at,
        updated_at=cart.updated_at,
        items=[],
        vendor_groups=cart_summary.get("vendor_groups", []),
        total_items=cart_summary["total_items"],
        total_quantity=cart_summary["total_quantity"],
        subtotal=cart_summary["subtotal"],
        delivery_fee=Decimal("0.00"),
        discount=Decimal("0.00"),
        tax=Decimal("0.00"),
        total=cart_summary["subtotal"],
        savings=Decimal("0.00"),
        is_empty=cart_summary["total_items"] == 0,
        has_unavailable_items=False,
    )


@router.put("/cart/items/{item_id}", response_model=CartResponse)
async def update_cart_item(
    item_id: uuid.UUID,
    item_data: CartItemUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update a cart item quantity.
    
    - **item_id**: Cart item UUID
    - **quantity**: New quantity (1-1000)
    """
    cart_service = CartService(db)
    
    try:
        cart_item, cart = await cart_service.update_item(
            cart_item_id=item_id,
            quantity=item_data.quantity,
            notes=item_data.notes,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    
    # Get updated cart summary
    cart_summary = await cart_service.get_cart_summary(current_user.id)
    
    return CartResponse(
        id=cart.id,
        user_id=current_user.id,
        session_id=None,
        created_at=cart.created_at,
        updated_at=cart.updated_at,
        items=[],
        vendor_groups=cart_summary.get("vendor_groups", []),
        total_items=cart_summary["total_items"],
        total_quantity=cart_summary["total_quantity"],
        subtotal=cart_summary["subtotal"],
        delivery_fee=Decimal("0.00"),
        discount=Decimal("0.00"),
        tax=Decimal("0.00"),
        total=cart_summary["subtotal"],
        savings=Decimal("0.00"),
        is_empty=cart_summary["total_items"] == 0,
        has_unavailable_items=False,
    )


@router.delete("/cart/items/{item_id}", response_model=CartResponse)
async def remove_cart_item(
    item_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Remove an item from the cart.
    
    - **item_id**: Cart item UUID to remove
    """
    cart_service = CartService(db)
    
    try:
        cart = await cart_service.remove_item(item_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    
    # Get updated cart summary
    cart_summary = await cart_service.get_cart_summary(current_user.id)
    
    return CartResponse(
        id=cart.id,
        user_id=current_user.id,
        session_id=None,
        created_at=cart.created_at,
        updated_at=cart.updated_at,
        items=[],
        vendor_groups=cart_summary.get("vendor_groups", []),
        total_items=cart_summary["total_items"],
        total_quantity=cart_summary["total_quantity"],
        subtotal=cart_summary["subtotal"],
        delivery_fee=Decimal("0.00"),
        discount=Decimal("0.00"),
        tax=Decimal("0.00"),
        total=cart_summary["subtotal"],
        savings=Decimal("0.00"),
        is_empty=cart_summary["total_items"] == 0,
        has_unavailable_items=False,
    )


@router.delete("/cart", response_model=MessageResponse)
async def clear_cart(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Clear all items from the cart.
    """
    cart_service = CartService(db)
    await cart_service.clear_cart(current_user.id)
    
    return MessageResponse(message="Cart cleared successfully")


@router.post("/cart/validate", response_model=CartValidationResponse)
async def validate_cart(
    address_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Validate cart for checkout.
    
    Checks:
    - All items have sufficient stock
    - All vendors deliver to the specified address
    - Cart is not empty
    
    - **address_id**: Delivery address UUID to validate against
    """
    cart_service = CartService(db)
    
    try:
        validation_result = await cart_service.validate_cart(
            user_id=current_user.id,
            address_id=address_id,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    
    return validation_result


@router.post("/cart/merge", response_model=CartResponse)
async def merge_carts(
    merge_data: CartMergeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Merge guest cart into user's cart on login.
    
    - **guest_session_id**: Guest cart session ID to merge
    """
    cart_service = CartService(db)
    
    try:
        guest_cart_id = uuid.UUID(merge_data.guest_session_id)
        cart = await cart_service.merge_carts(guest_cart_id, current_user.id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid guest session ID",
        )
    
    # Get updated cart summary
    cart_summary = await cart_service.get_cart_summary(current_user.id)
    
    return CartResponse(
        id=cart.id,
        user_id=current_user.id,
        session_id=None,
        created_at=cart.created_at,
        updated_at=cart.updated_at,
        items=[],
        vendor_groups=cart_summary.get("vendor_groups", []),
        total_items=cart_summary["total_items"],
        total_quantity=cart_summary["total_quantity"],
        subtotal=cart_summary["subtotal"],
        delivery_fee=Decimal("0.00"),
        discount=Decimal("0.00"),
        tax=Decimal("0.00"),
        total=cart_summary["subtotal"],
        savings=Decimal("0.00"),
        is_empty=cart_summary["total_items"] == 0,
        has_unavailable_items=False,
    )
