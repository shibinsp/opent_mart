"""
Main API router for v1 endpoints.
"""
from fastapi import APIRouter

from app.api.v1 import auth, users, products, categories, vendors, delivery, delivery_staff
from app.api.v1 import cart, orders, addresses, payments, admin, notifications

api_router = APIRouter()

# Include auth routes
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])

# Include user routes
api_router.include_router(users.router, prefix="/users", tags=["users"])

# Include product routes
api_router.include_router(products.router, tags=["products"])

# Include category routes
api_router.include_router(categories.router, tags=["categories"])

# Include vendor routes
api_router.include_router(vendors.router, prefix="/vendors", tags=["vendors"])

# Include delivery management routes (vendor side)
api_router.include_router(delivery.router, tags=["delivery-management"])

# Include delivery staff app routes
api_router.include_router(delivery_staff.router, tags=["delivery-staff"])

# Include cart routes
api_router.include_router(cart.router, tags=["cart"])

# Include order routes
api_router.include_router(orders.router, tags=["orders"])

# Include address routes
api_router.include_router(addresses.router, tags=["addresses"])

# Include payment routes
api_router.include_router(payments.router, tags=["payments"])

# Include admin routes
api_router.include_router(admin.router, tags=["admin"])

# Include notification routes
api_router.include_router(notifications.router, tags=["notifications"])
