"""
Opent Marketplace - Dummy Data Seeder

This script populates the database with sample data for demo purposes.
Run: python -m app.scripts.seed_data
"""

import asyncio
import uuid
from datetime import datetime, timedelta, date, time
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import async_session
from app.models import (
    User, UserRole, Vendor, VendorStatus, KYCStatus,
    Category, Product, Address, Order, OrderStatus, OrderItem,
    PaymentMethod, PaymentStatus, Review, Cart, CartItem,
    DeliverySlot, VendorSchedule, KYCDocument, DocumentType,
    Notification, NotificationType
)
# Demo mode: using simple password hashing for demo purposes
# In production, use proper bcrypt hashing
from app.core.security import get_password_hash

# For demo, we'll use a pre-computed hash for "pass123"
DEMO_PASSWORD_HASH = "$2b$12$ZD7GzSzP.PRfJnmHZQ2Kn.4j6dm1WNQ4Td/UdzbuT2qGD3tTgW4bK"


# Sample image URLs from Unsplash (free to use)
CATEGORY_IMAGES = {
    "groceries": "https://images.unsplash.com/photo-1542838132-92c53300491e?w=400",
    "fruits": "https://images.unsplash.com/photo-1610832958506-aa56368176cf?w=400",
    "vegetables": "https://images.unsplash.com/photo-1566385101042-1a0aa0c1268c?w=400",
    "dairy": "https://images.unsplash.com/photo-1628088062854-d1870b4553da?w=400",
    "bakery": "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400",
    "beverages": "https://images.unsplash.com/photo-1625772299848-391b6a87d7b3?w=400",
    "snacks": "https://images.unsplash.com/photo-1621447504864-d8686e12698c?w=400",
    "household": "https://images.unsplash.com/photo-1556910103-1c02745aae4d?w=400",
}

VENDOR_IMAGES = [
    "https://images.unsplash.com/photo-1578916171728-46686eac8d58?w=400",
    "https://images.unsplash.com/photo-1604719312566-8912e9227c6a?w=400",
    "https://images.unsplash.com/photo-1533900298318-6b8da08a523e?w=400",
    "https://images.unsplash.com/photo-1542838132-92c53300491e?w=400",
    "https://images.unsplash.com/photo-1604719312566-8912e9227c6a?w=400",
]

PRODUCT_IMAGES = {
    "apple": "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?w=400",
    "banana": "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=400",
    "orange": "https://images.unsplash.com/photo-1582979512210-99b6a53386f9?w=400",
    "milk": "https://images.unsplash.com/photo-1563636619-e9143da7973b?w=400",
    "bread": "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400",
    "eggs": "https://images.unsplash.com/photo-1582722872445-44dc5f7e3c8f?w=400",
    "cheese": "https://images.unsplash.com/photo-1552767059-ce182ead6c1b?w=400",
    "butter": "https://images.unsplash.com/photo-1589985270826-4b7bb135bc9d?w=400",
    "yogurt": "https://images.unsplash.com/photo-1488477181946-6428a0291777?w=400",
    "tomato": "https://images.unsplash.com/photo-1592924357228-91a4daadcfea?w=400",
    "potato": "https://images.unsplash.com/photo-1518977676601-b53f82ber40f?w=400",
    "onion": "https://images.unsplash.com/photo-1618512496248-a07fe83aa8cb?w=400",
    "carrot": "https://images.unsplash.com/photo-1598170845058-32b9d6a5da37?w=400",
    "spinach": "https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=400",
    "rice": "https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400",
    "flour": "https://images.unsplash.com/photo-1627485937980-221c88ac04f9?w=400",
    "sugar": "https://images.unsplash.com/photo-1622484212850-eb596d769edc?w=400",
    "oil": "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?w=400",
    "chips": "https://images.unsplash.com/photo-1566478989037-eec170784d0b?w=400",
    "cookies": "https://images.unsplash.com/photo-1499636136210-6f4ee915583e?w=400",
    "chocolate": "https://images.unsplash.com/photo-1549007994-cb92caebd54b?w=400",
    "juice": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=400",
    "soda": "https://images.unsplash.com/photo-1622483767028-3f66f32aef97?w=400",
    "water": "https://images.unsplash.com/photo-1548839140-29a749e1cf4d?w=400",
    "coffee": "https://images.unsplash.com/photo-1559056199-641a0ac8b55e?w=400",
    "tea": "https://images.unsplash.com/photo-1544787219-7f47ccb76574?w=400",
    "shampoo": "https://images.unsplash.com/photo-1556228578-0d85b1a4d571?w=400",
    "soap": "https://images.unsplash.com/photo-1600857062241-98e5dba7f214?w=400",
    "toothpaste": "https://images.unsplash.com/photo-1559671088-795c793c5eb3?w=400",
    "detergent": "https://images.unsplash.com/photo-1583947581924-860bda6a26df?w=400",
}

USER_AVATARS = [
    "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=200",
    "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=200",
    "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=200",
    "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=200",
    "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=200",
]


async def create_categories(db: AsyncSession) -> list[Category]:
    """Create sample categories."""
    categories_data = [
        {
            "name": "Fresh Fruits",
            "slug": "fresh-fruits",
            "description": "Farm-fresh fruits delivered to your doorstep",
            "image_url": CATEGORY_IMAGES["fruits"],
            "sort_order": 1,
        },
        {
            "name": "Fresh Vegetables",
            "slug": "fresh-vegetables",
            "description": "Organic and fresh vegetables",
            "image_url": CATEGORY_IMAGES["vegetables"],
            "sort_order": 2,
        },
        {
            "name": "Dairy & Eggs",
            "slug": "dairy-eggs",
            "description": "Fresh milk, cheese, eggs and more",
            "image_url": CATEGORY_IMAGES["dairy"],
            "sort_order": 3,
        },
        {
            "name": "Bakery",
            "slug": "bakery",
            "description": "Fresh bread, cakes and baked goods",
            "image_url": CATEGORY_IMAGES["bakery"],
            "sort_order": 4,
        },
        {
            "name": "Beverages",
            "slug": "beverages",
            "description": "Juices, soft drinks, coffee and tea",
            "image_url": CATEGORY_IMAGES["beverages"],
            "sort_order": 5,
        },
        {
            "name": "Snacks",
            "slug": "snacks",
            "description": "Chips, cookies and munchies",
            "image_url": CATEGORY_IMAGES["snacks"],
            "sort_order": 6,
        },
        {
            "name": "Staples",
            "slug": "staples",
            "description": "Rice, flour, pulses and more",
            "image_url": CATEGORY_IMAGES["groceries"],
            "sort_order": 7,
        },
        {
            "name": "Household",
            "slug": "household",
            "description": "Cleaning supplies and personal care",
            "image_url": CATEGORY_IMAGES["household"],
            "sort_order": 8,
        },
    ]
    
    categories = []
    for data in categories_data:
        category = Category(**data, is_active=True)
        db.add(category)
        categories.append(category)
    
    await db.commit()
    for cat in categories:
        await db.refresh(cat)
    
    print(f"✅ Created {len(categories)} categories")
    return categories


async def create_users(db: AsyncSession) -> dict[str, list[User]]:
    """Create sample users for all roles."""
    # Customers
    customers_data = [
        {"phone": "1234567890", "full_name": "John Smith", "email": "john@example.com"},
        {"phone": "1234567891", "full_name": "Sarah Johnson", "email": "sarah@example.com"},
        {"phone": "1234567892", "full_name": "Michael Brown", "email": "michael@example.com"},
        {"phone": "1234567893", "full_name": "Emily Davis", "email": "emily@example.com"},
        {"phone": "1234567894", "full_name": "David Wilson", "email": "david@example.com"},
    ]
    
    # Vendors
    vendors_data = [
        {"phone": "1987654321", "full_name": "Raj Patel", "email": "raj@freshmart.com"},
        {"phone": "1987654322", "full_name": "Maria Garcia", "email": "maria@organics.com"},
        {"phone": "1987654323", "full_name": "Ahmed Hassan", "email": "ahmed@dailyneeds.com"},
        {"phone": "1987654324", "full_name": "Lisa Chen", "email": "lisa@asianmart.com"},
        {"phone": "1987654325", "full_name": "Tom Anderson", "email": "tom@bakery.com"},
    ]
    
    # Delivery staff
    delivery_data = [
        {"phone": "1122334455", "full_name": "Alex Rivera", "email": "alex@delivery.com"},
        {"phone": "1122334456", "full_name": "Sam Taylor", "email": "sam@delivery.com"},
        {"phone": "1122334457", "full_name": "Jordan Lee", "email": "jordan@delivery.com"},
    ]
    
    # Admin
    admin_data = [
        {"phone": "1999888777", "full_name": "Admin User", "email": "admin@opent.com"},
    ]
    
    created_users = {"customers": [], "vendors": [], "delivery": [], "admin": []}
    
    # Create customers
    for i, data in enumerate(customers_data):
        user = User(
            id=uuid.uuid4(),
            phone=data["phone"],
            email=data["email"],
            full_name=data["full_name"],
            role=UserRole.CUSTOMER,
            password_hash=DEMO_PASSWORD_HASH,
            is_active=True,
            is_verified=True,
            avatar_url=USER_AVATARS[i % len(USER_AVATARS)],
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(user)
        created_users["customers"].append(user)
    
    # Create vendor users
    for i, data in enumerate(vendors_data):
        user = User(
            id=uuid.uuid4(),
            phone=data["phone"],
            email=data["email"],
            full_name=data["full_name"],
            role=UserRole.VENDOR,
            password_hash=DEMO_PASSWORD_HASH,
            is_active=True,
            is_verified=True,
            avatar_url=USER_AVATARS[i % len(USER_AVATARS)],
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(user)
        created_users["vendors"].append(user)
    
    # Create delivery staff
    for i, data in enumerate(delivery_data):
        user = User(
            id=uuid.uuid4(),
            phone=data["phone"],
            email=data["email"],
            full_name=data["full_name"],
            role=UserRole.DELIVERY,
            password_hash=DEMO_PASSWORD_HASH,
            is_active=True,
            is_verified=True,
            avatar_url=USER_AVATARS[i % len(USER_AVATARS)],
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(user)
        created_users["delivery"].append(user)
    
    # Create admin
    for data in admin_data:
        user = User(
            id=uuid.uuid4(),
            phone=data["phone"],
            email=data["email"],
            full_name=data["full_name"],
            role=UserRole.ADMIN,
            password_hash=DEMO_PASSWORD_HASH,
            is_active=True,
            is_verified=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(user)
        created_users["admin"].append(user)
    
    await db.commit()
    
    # Refresh all users
    for role_users in created_users.values():
        for user in role_users:
            await db.refresh(user)
    
    print(f"✅ Created {sum(len(v) for v in created_users.values())} users")
    return created_users


async def create_vendors(db: AsyncSession, vendor_users: list[User]) -> list[Vendor]:
    """Create vendor profiles."""
    vendors_data = [
        {
            "business_name": "Fresh Mart",
            "business_type": "grocery",
            "description": "Your neighborhood fresh grocery store. We offer the best quality fruits, vegetables, and daily essentials at competitive prices.",
            "address": "123 Main Street, Downtown",
            "pincode": "10001",
            "latitude": Decimal("40.7128"),
            "longitude": Decimal("-74.0060"),
            "delivery_radius_km": Decimal("5.00"),
            "status": VendorStatus.APPROVED,
            "kyc_status": KYCStatus.VERIFIED,
            "is_online": True,
            "shop_image_url": VENDOR_IMAGES[0],
        },
        {
            "business_name": "Organic Paradise",
            "business_type": "grocery",
            "description": "100% organic and natural products. Certified organic store offering farm-fresh produce directly from local farmers.",
            "address": "456 Green Avenue, Eco District",
            "pincode": "10002",
            "latitude": Decimal("40.7228"),
            "longitude": Decimal("-73.9960"),
            "delivery_radius_km": Decimal("3.50"),
            "status": VendorStatus.APPROVED,
            "kyc_status": KYCStatus.VERIFIED,
            "is_online": True,
            "shop_image_url": VENDOR_IMAGES[1],
        },
        {
            "business_name": "Daily Needs Store",
            "business_type": "general",
            "description": "Everything you need for your daily life. From groceries to household items, we have it all at affordable prices.",
            "address": "789 Market Street, Shopping District",
            "pincode": "10003",
            "latitude": Decimal("40.7028"),
            "longitude": Decimal("-74.0160"),
            "delivery_radius_km": Decimal("4.00"),
            "status": VendorStatus.APPROVED,
            "kyc_status": KYCStatus.VERIFIED,
            "is_online": True,
            "shop_image_url": VENDOR_IMAGES[2],
        },
        {
            "business_name": "Asian Spice Market",
            "business_type": "grocery",
            "description": "Authentic Asian groceries and spices. Specializing in Indian, Chinese, and Thai ingredients.",
            "address": "321 Spice Road, Cultural District",
            "pincode": "10004",
            "latitude": Decimal("40.7328"),
            "longitude": Decimal("-73.9860"),
            "delivery_radius_km": Decimal("6.00"),
            "status": VendorStatus.APPROVED,
            "kyc_status": KYCStatus.VERIFIED,
            "is_online": True,
            "shop_image_url": VENDOR_IMAGES[3],
        },
        {
            "business_name": "Sunrise Bakery",
            "business_type": "bakery",
            "description": "Freshly baked goods every morning. Bread, cakes, pastries, and custom cakes for all occasions.",
            "address": "654 Baker Street, Foodie Lane",
            "pincode": "10005",
            "latitude": Decimal("40.7428"),
            "longitude": Decimal("-74.0260"),
            "delivery_radius_km": Decimal("3.00"),
            "status": VendorStatus.APPROVED,
            "kyc_status": KYCStatus.VERIFIED,
            "is_online": True,
            "shop_image_url": VENDOR_IMAGES[4],
        },
    ]
    
    vendors = []
    for i, data in enumerate(vendors_data):
        vendor = Vendor(
            id=uuid.uuid4(),
            user_id=vendor_users[i].id,
            **data,
            max_orders_per_slot=20,
            commission_rate=Decimal("10.00"),
            avg_rating=Decimal("4.50") if i < 3 else Decimal("4.00"),
            total_reviews=50 + i * 10,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(vendor)
        vendors.append(vendor)
    
    await db.commit()
    for vendor in vendors:
        await db.refresh(vendor)
    
    print(f"✅ Created {len(vendors)} vendors")
    return vendors


async def create_products(db: AsyncSession, vendors: list[Vendor], categories: list[Category]) -> list[Product]:
    """Create sample products for each vendor."""
    products_data = [
        # Fresh Fruits (Category 0)
        {"name": "Red Apples", "category_idx": 0, "mrp": 5.99, "selling_price": 4.99, "unit": "kg", "stock": 100, "image": PRODUCT_IMAGES["apple"]},
        {"name": "Bananas", "category_idx": 0, "mrp": 2.99, "selling_price": 1.99, "unit": "dozen", "stock": 150, "image": PRODUCT_IMAGES["banana"]},
        {"name": "Fresh Oranges", "category_idx": 0, "mrp": 6.99, "selling_price": 5.49, "unit": "kg", "stock": 80, "image": PRODUCT_IMAGES["orange"]},
        
        # Vegetables (Category 1)
        {"name": "Fresh Tomatoes", "category_idx": 1, "mrp": 3.99, "selling_price": 2.99, "unit": "kg", "stock": 120, "image": PRODUCT_IMAGES["tomato"]},
        {"name": "Potatoes", "category_idx": 1, "mrp": 2.49, "selling_price": 1.99, "unit": "kg", "stock": 200, "image": PRODUCT_IMAGES["potato"]},
        {"name": "Onions", "category_idx": 1, "mrp": 2.99, "selling_price": 2.49, "unit": "kg", "stock": 180, "image": PRODUCT_IMAGES["onion"]},
        {"name": "Fresh Carrots", "category_idx": 1, "mrp": 3.49, "selling_price": 2.79, "unit": "kg", "stock": 90, "image": PRODUCT_IMAGES["carrot"]},
        {"name": "Spinach Bunch", "category_idx": 1, "mrp": 1.99, "selling_price": 1.49, "unit": "bunch", "stock": 60, "image": PRODUCT_IMAGES["spinach"]},
        
        # Dairy (Category 2)
        {"name": "Fresh Milk", "category_idx": 2, "mrp": 4.99, "selling_price": 3.99, "unit": "litre", "stock": 50, "image": PRODUCT_IMAGES["milk"]},
        {"name": "Farm Eggs", "category_idx": 2, "mrp": 5.99, "selling_price": 4.99, "unit": "dozen", "stock": 40, "image": PRODUCT_IMAGES["eggs"]},
        {"name": "Cheddar Cheese", "category_idx": 2, "mrp": 8.99, "selling_price": 7.49, "unit": "pack", "stock": 30, "image": PRODUCT_IMAGES["cheese"]},
        {"name": "Butter", "category_idx": 2, "mrp": 6.99, "selling_price": 5.99, "unit": "pack", "stock": 45, "image": PRODUCT_IMAGES["butter"]},
        {"name": "Greek Yogurt", "category_idx": 2, "mrp": 4.49, "selling_price": 3.99, "unit": "cup", "stock": 35, "image": PRODUCT_IMAGES["yogurt"]},
        
        # Bakery (Category 3)
        {"name": "Sliced Bread", "category_idx": 3, "mrp": 3.99, "selling_price": 2.99, "unit": "loaf", "stock": 25, "image": PRODUCT_IMAGES["bread"]},
        {"name": "Chocolate Cookies", "category_idx": 3, "mrp": 5.99, "selling_price": 4.49, "unit": "pack", "stock": 40, "image": PRODUCT_IMAGES["cookies"]},
        
        # Beverages (Category 4)
        {"name": "Orange Juice", "category_idx": 4, "mrp": 5.99, "selling_price": 4.99, "unit": "bottle", "stock": 30, "image": PRODUCT_IMAGES["juice"]},
        {"name": "Sparkling Water", "category_idx": 4, "mrp": 2.99, "selling_price": 1.99, "unit": "bottle", "stock": 100, "image": PRODUCT_IMAGES["water"]},
        {"name": "Ground Coffee", "category_idx": 4, "mrp": 12.99, "selling_price": 9.99, "unit": "pack", "stock": 20, "image": PRODUCT_IMAGES["coffee"]},
        {"name": "Green Tea", "category_idx": 4, "mrp": 6.99, "selling_price": 5.49, "unit": "box", "stock": 25, "image": PRODUCT_IMAGES["tea"]},
        
        # Snacks (Category 5)
        {"name": "Potato Chips", "category_idx": 5, "mrp": 3.99, "selling_price": 2.99, "unit": "pack", "stock": 80, "image": PRODUCT_IMAGES["chips"]},
        {"name": "Dark Chocolate", "category_idx": 5, "mrp": 4.99, "selling_price": 3.99, "unit": "bar", "stock": 50, "image": PRODUCT_IMAGES["chocolate"]},
        
        # Staples (Category 6)
        {"name": "Basmati Rice", "category_idx": 6, "mrp": 15.99, "selling_price": 12.99, "unit": "kg", "stock": 40, "image": PRODUCT_IMAGES["rice"]},
        {"name": "Wheat Flour", "category_idx": 6, "mrp": 5.99, "selling_price": 4.49, "unit": "kg", "stock": 60, "image": PRODUCT_IMAGES["flour"]},
        {"name": "White Sugar", "category_idx": 6, "mrp": 4.99, "selling_price": 3.99, "unit": "kg", "stock": 70, "image": PRODUCT_IMAGES["sugar"]},
        {"name": "Cooking Oil", "category_idx": 6, "mrp": 8.99, "selling_price": 7.49, "unit": "litre", "stock": 45, "image": PRODUCT_IMAGES["oil"]},
        
        # Household (Category 7)
        {"name": "Shampoo", "category_idx": 7, "mrp": 8.99, "selling_price": 6.99, "unit": "bottle", "stock": 30, "image": PRODUCT_IMAGES["shampoo"]},
        {"name": "Hand Soap", "category_idx": 7, "mrp": 3.99, "selling_price": 2.99, "unit": "pack", "stock": 50, "image": PRODUCT_IMAGES["soap"]},
        {"name": "Toothpaste", "category_idx": 7, "mrp": 4.99, "selling_price": 3.49, "unit": "tube", "stock": 40, "image": PRODUCT_IMAGES["toothpaste"]},
        {"name": "Laundry Detergent", "category_idx": 7, "mrp": 14.99, "selling_price": 11.99, "unit": "pack", "stock": 25, "image": PRODUCT_IMAGES["detergent"]},
    ]
    
    products = []
    for i, data in enumerate(products_data):
        # Assign products to vendors in round-robin fashion
        vendor_idx = i % len(vendors)
        
        product = Product(
            id=uuid.uuid4(),
            vendor_id=vendors[vendor_idx].id,
            category_id=categories[data["category_idx"]].id,
            name=data["name"],
            description=f"Premium quality {data['name'].lower()} from {vendors[vendor_idx].business_name}. Fresh and authentic.",
            image_url=data["image"],
            mrp=Decimal(str(data["mrp"])),
            selling_price=Decimal(str(data["selling_price"])),
            unit=data["unit"],
            stock_quantity=data["stock"],
            low_stock_threshold=10,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(product)
        products.append(product)
    
    await db.commit()
    for product in products:
        await db.refresh(product)
    
    print(f"✅ Created {len(products)} products")
    return products


async def create_addresses(db: AsyncSession, customers: list[User]) -> list[Address]:
    """Create sample addresses for customers."""
    addresses_data = [
        {"user_idx": 0, "label": "Home", "recipient": "John Smith", "line1": "123 Oak Street", "city": "New York", "state": "NY", "pincode": "10001", "is_default": True},
        {"user_idx": 0, "label": "Work", "recipient": "John Smith", "line1": "456 Business Ave", "city": "New York", "state": "NY", "pincode": "10002", "is_default": False},
        {"user_idx": 1, "label": "Home", "recipient": "Sarah Johnson", "line1": "789 Maple Drive", "city": "New York", "state": "NY", "pincode": "10003", "is_default": True},
        {"user_idx": 2, "label": "Home", "recipient": "Michael Brown", "line1": "321 Pine Road", "city": "New York", "state": "NY", "pincode": "10004", "is_default": True},
        {"user_idx": 3, "label": "Home", "recipient": "Emily Davis", "line1": "654 Elm Street", "city": "New York", "state": "NY", "pincode": "10001", "is_default": True},
    ]
    
    addresses = []
    for data in addresses_data:
        address = Address(
            id=uuid.uuid4(),
            user_id=customers[data["user_idx"]].id,
            label=data["label"],
            recipient_name=data["recipient"],
            address_line1=data["line1"],
            city=data["city"],
            state=data["state"],
            pincode=data["pincode"],
            is_default=data["is_default"],
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(address)
        addresses.append(address)
    
    await db.commit()
    for addr in addresses:
        await db.refresh(addr)
    
    print(f"✅ Created {len(addresses)} addresses")
    return addresses


async def create_orders(db: AsyncSession, customers: list[User], vendors: list[Vendor], 
                       products: list[Product], delivery_staff: list[User]) -> list[Order]:
    """Create sample orders."""
    orders_data = [
        {
            "customer_idx": 0,
            "vendor_idx": 0,
            "status": OrderStatus.DELIVERED,
            "payment_method": PaymentMethod.CARD,
            "payment_status": PaymentStatus.CAPTURED,
            "items": [(0, 2), (3, 1)],  # (product_idx, quantity)
            "delivery_idx": 0,
        },
        {
            "customer_idx": 1,
            "vendor_idx": 1,
            "status": OrderStatus.OUT_FOR_DELIVERY,
            "payment_method": PaymentMethod.UPI,
            "payment_status": PaymentStatus.CAPTURED,
            "items": [(1, 1), (5, 2)],
            "delivery_idx": 1,
        },
        {
            "customer_idx": 2,
            "vendor_idx": 2,
            "status": OrderStatus.PREPARING,
            "payment_method": PaymentMethod.COD,
            "payment_status": PaymentStatus.PENDING,
            "items": [(8, 2), (9, 1)],
            "delivery_idx": None,
        },
        {
            "customer_idx": 0,
            "vendor_idx": 3,
            "status": OrderStatus.PENDING,
            "payment_method": PaymentMethod.WALLET,
            "payment_status": PaymentStatus.AUTHORIZED,
            "items": [(15, 1), (16, 2)],
            "delivery_idx": None,
        },
        {
            "customer_idx": 3,
            "vendor_idx": 4,
            "status": OrderStatus.READY,
            "payment_method": PaymentMethod.CARD,
            "payment_status": PaymentStatus.CAPTURED,
            "items": [(12, 1), (13, 1)],
            "delivery_idx": 2,
        },
    ]
    
    orders = []
    for i, data in enumerate(orders_data):
        # Calculate totals
        subtotal = Decimal("0")
        for prod_idx, qty in data["items"]:
            subtotal += products[prod_idx].selling_price * qty
        
        delivery_fee = Decimal("2.99")
        tax = subtotal * Decimal("0.08")  # 8% tax
        total = subtotal + delivery_fee + tax
        
        order = Order(
            id=uuid.uuid4(),
            order_number=f"ORD-20240224-{10000 + i}",
            customer_id=customers[data["customer_idx"]].id,
            vendor_id=vendors[data["vendor_idx"]].id,
            delivery_person_id=delivery_staff[data["delivery_idx"]].id if data["delivery_idx"] is not None else None,
            status=data["status"],
            subtotal=subtotal,
            delivery_fee=delivery_fee,
            discount=Decimal("0"),
            tax=tax.quantize(Decimal("0.01")),
            total=total.quantize(Decimal("0.01")),
            payment_method=data["payment_method"],
            payment_status=data["payment_status"],
            delivery_address={
                "line1": "123 Sample Street",
                "city": "New York",
                "state": "NY",
                "pincode": "10001"
            },
            delivery_slot_start=datetime.utcnow() + timedelta(hours=2),
            delivery_slot_end=datetime.utcnow() + timedelta(hours=4),
            delivery_otp="1234" if data["status"] in [OrderStatus.OUT_FOR_DELIVERY, OrderStatus.READY] else None,
            idempotency_key=str(uuid.uuid4()),
            placed_at=datetime.utcnow() - timedelta(days=i),
            accepted_at=datetime.utcnow() - timedelta(days=i, hours=23) if data["status"] != OrderStatus.PENDING else None,
            delivered_at=datetime.utcnow() - timedelta(days=i, hours=20) if data["status"] == OrderStatus.DELIVERED else None,
            created_at=datetime.utcnow() - timedelta(days=i),
            updated_at=datetime.utcnow(),
        )
        db.add(order)
        orders.append(order)
    
    await db.commit()
    for order in orders:
        await db.refresh(order)
    
    # Create order items
    for i, data in enumerate(orders_data):
        for prod_idx, qty in data["items"]:
            product = products[prod_idx]
            order_item = OrderItem(
                id=uuid.uuid4(),
                order_id=orders[i].id,
                product_id=product.id,
                product_name=product.name,
                quantity=qty,
                unit_price=product.selling_price,
                total_price=product.selling_price * qty,
            )
            db.add(order_item)
    
    await db.commit()
    print(f"✅ Created {len(orders)} orders with items")
    return orders


async def create_reviews(db: AsyncSession, customers: list[User], vendors: list[Vendor], 
                        orders: list[Order]) -> list[Review]:
    """Create sample reviews."""
    reviews_data = [
        {"customer_idx": 0, "vendor_idx": 0, "order_idx": 0, "rating": 5, "delivery_rating": 5, 
         "text": "Excellent quality products! The fruits were fresh and delivery was on time."},
        {"customer_idx": 1, "vendor_idx": 1, "order_idx": 1, "rating": 4, "delivery_rating": 5,
         "text": "Great organic selection. Prices are a bit high but quality is worth it."},
        {"customer_idx": 2, "vendor_idx": 2, "order_idx": 2, "rating": 5, "delivery_rating": 4,
         "text": "Very convenient and good customer service. Will order again!"},
    ]
    
    reviews = []
    for data in reviews_data:
        review = Review(
            id=uuid.uuid4(),
            order_id=orders[data["order_idx"]].id,
            customer_id=customers[data["customer_idx"]].id,
            vendor_id=vendors[data["vendor_idx"]].id,
            rating=data["rating"],
            delivery_rating=data["delivery_rating"],
            review_text=data["text"],
            created_at=datetime.utcnow() - timedelta(days=data["order_idx"]),
        )
        db.add(review)
        reviews.append(review)
    
    await db.commit()
    for review in reviews:
        await db.refresh(review)
    
    print(f"✅ Created {len(reviews)} reviews")
    return reviews


async def create_delivery_slots(db: AsyncSession, vendors: list[Vendor]) -> list[DeliverySlot]:
    """Create sample delivery slots for vendors."""
    slots = []
    today = date.today()
    
    for vendor in vendors:
        for day_offset in range(3):  # Today + 2 days
            slot_date = today + timedelta(days=day_offset)
            
            # Morning slot
            slot1 = DeliverySlot(
                id=uuid.uuid4(),
                vendor_id=vendor.id,
                slot_date=slot_date,
                start_time=time(9, 0),
                end_time=time(12, 0),
                max_orders=vendor.max_orders_per_slot,
                current_orders=0,
                is_available=True,
            )
            db.add(slot1)
            slots.append(slot1)
            
            # Afternoon slot
            slot2 = DeliverySlot(
                id=uuid.uuid4(),
                vendor_id=vendor.id,
                slot_date=slot_date,
                start_time=time(14, 0),
                end_time=time(17, 0),
                max_orders=vendor.max_orders_per_slot,
                current_orders=0,
                is_available=True,
            )
            db.add(slot2)
            slots.append(slot2)
            
            # Evening slot
            slot3 = DeliverySlot(
                id=uuid.uuid4(),
                vendor_id=vendor.id,
                slot_date=slot_date,
                start_time=time(18, 0),
                end_time=time(21, 0),
                max_orders=vendor.max_orders_per_slot,
                current_orders=0,
                is_available=True,
            )
            db.add(slot3)
            slots.append(slot3)
    
    await db.commit()
    print(f"✅ Created {len(slots)} delivery slots")
    return slots


async def create_vendor_schedules(db: AsyncSession, vendors: list[Vendor]) -> list[VendorSchedule]:
    """Create weekly schedules for vendors."""
    schedules = []
    
    for vendor in vendors:
        for day in range(7):  # Monday to Sunday
            schedule = VendorSchedule(
                id=uuid.uuid4(),
                vendor_id=vendor.id,
                day_of_week=day,
                open_time=time(8, 0) if day < 6 else time(9, 0),  # Sunday opens later
                close_time=time(21, 0) if day < 6 else time(18, 0),  # Sunday closes earlier
                is_closed=False if day < 7 else True,  # All days open for now
            )
            db.add(schedule)
            schedules.append(schedule)
    
    await db.commit()
    print(f"✅ Created {len(schedules)} vendor schedules")
    return schedules


async def create_kyc_documents(db: AsyncSession, vendors: list[Vendor], vendor_users: list[User]) -> list[KYCDocument]:
    """Create sample KYC documents."""
    documents = []
    
    for i, (vendor, user) in enumerate(zip(vendors, vendor_users)):
        # Shop License
        doc1 = KYCDocument(
            id=uuid.uuid4(),
            user_id=user.id,
            vendor_id=vendor.id,
            document_type=DocumentType.SHOP_LICENSE,
            document_number=f"SL{100000 + i}",
            document_url="https://images.unsplash.com/photo-1586281380349-632531db7ed4?w=400",
            file_name="shop_license.pdf",
            file_size=1024000,
            mime_type=True,
            is_verified=True,
            verified_at=datetime.utcnow(),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(doc1)
        documents.append(doc1)
        
        # ID Document
        doc2 = KYCDocument(
            id=uuid.uuid4(),
            user_id=user.id,
            vendor_id=vendor.id,
            document_type=DocumentType.AADHAAR if i % 2 == 0 else DocumentType.PAN,
            document_number=f"ID{200000 + i}",
            document_url="https://images.unsplash.com/photo-1586281380349-632531db7ed4?w=400",
            file_name="id_document.pdf",
            file_size=512000,
            mime_type=True,
            is_verified=True,
            verified_at=datetime.utcnow(),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(doc2)
        documents.append(doc2)
    
    await db.commit()
    print(f"✅ Created {len(documents)} KYC documents")
    return documents


async def create_notifications(db: AsyncSession, users: list[User]) -> list[Notification]:
    """Create sample notifications."""
    notifications_data = [
        {"user_idx": 0, "type": NotificationType.ORDER_DELIVERED, "title": "Order Delivered", 
         "body": "Your order ORD-20240224-10000 has been delivered successfully!"},
        {"user_idx": 0, "type": NotificationType.PROMOTION, "title": "Special Offer!",
         "body": "Get 20% off on your next order. Use code FRESH20"},
        {"user_idx": 1, "type": NotificationType.ORDER_OUT_FOR_DELIVERY, "title": "Out for Delivery",
         "body": "Your order is on the way! Expected delivery in 30 minutes."},
        {"user_idx": 2, "type": NotificationType.VENDOR_APPROVED, "title": "Vendor Approved",
         "body": "Congratulations! Your vendor account has been approved."},
    ]
    
    notifications = []
    for data in notifications_data:
        notification = Notification(
            id=uuid.uuid4(),
            user_id=users[data["user_idx"]].id,
            type=data["type"],
            title=data["title"],
            body=data["body"],
            push_sent=True,
            is_read=False,
            created_at=datetime.utcnow(),
        )
        db.add(notification)
        notifications.append(notification)
    
    await db.commit()
    print(f"✅ Created {len(notifications)} notifications")
    return notifications


async def seed_database():
    """Main function to seed the database."""
    print("\n🌱 Seeding Opent Marketplace Database...\n")
    
    async with async_session() as db:
        try:
            # Create categories first
            categories = await create_categories(db)
            
            # Create users
            users = await create_users(db)
            
            # Create vendor profiles
            vendors = await create_vendors(db, users["vendors"])
            
            # Create products
            products = await create_products(db, vendors, categories)
            
            # Create addresses
            addresses = await create_addresses(db, users["customers"])
            
            # Create delivery slots
            slots = await create_delivery_slots(db, vendors)
            
            # Create vendor schedules
            schedules = await create_vendor_schedules(db, vendors)
            
            # Create KYC documents
            kyc_docs = await create_kyc_documents(db, vendors, users["vendors"])
            
            # Create orders
            orders = await create_orders(db, users["customers"], vendors, products, users["delivery"])
            
            # Create reviews
            reviews = await create_reviews(db, users["customers"], vendors, orders)
            
            # Create notifications
            notifications = await create_notifications(db, users["customers"] + users["vendors"])
            
            print("\n✅ Database seeding completed successfully!")
            print("\n📊 Summary:")
            print(f"   • Categories: {len(categories)}")
            print(f"   • Users: {sum(len(v) for v in users.values())} (Customers: {len(users['customers'])}, Vendors: {len(users['vendors'])}, Delivery: {len(users['delivery'])}, Admin: {len(users['admin'])})")
            print(f"   • Vendors: {len(vendors)}")
            print(f"   • Products: {len(products)}")
            print(f"   • Addresses: {len(addresses)}")
            print(f"   • Orders: {len(orders)}")
            print(f"   • Reviews: {len(reviews)}")
            print(f"   • Delivery Slots: {len(slots)}")
            print(f"   • Notifications: {len(notifications)}")
            
            print("\n🔑 Login Credentials:")
            print("   Customer: 1234567890 / pass123")
            print("   Vendor: 1987654321 / pass123")
            print("   Delivery: 1122334455 / pass123")
            print("   Admin: 1999888777 / admin12")
            
        except Exception as e:
            print(f"\n❌ Error seeding database: {e}")
            await db.rollback()
            raise


if __name__ == "__main__":
    asyncio.run(seed_database())
