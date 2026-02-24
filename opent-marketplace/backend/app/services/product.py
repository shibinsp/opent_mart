"""
Product service for business logic.
"""
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional, Dict, Any
from math import radians, cos, sin, asin, sqrt

from sqlalchemy import select, and_, or_, func, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.product import Product
from app.models.vendor import Vendor, VendorStatus
from app.models.category import Category
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductFilterParams,
    ProductBulkUploadItem,
)


class ProductService:
    """Service class for product-related operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_product(self, vendor_id: uuid.UUID, product_data: ProductCreate) -> Product:
        """
        Create a new product for a vendor.
        
        Args:
            vendor_id: The vendor ID
            product_data: Product creation data
            
        Returns:
            Created Product object
        """
        # Verify vendor exists and is approved
        vendor_result = await self.db.execute(
            select(Vendor).where(
                and_(
                    Vendor.id == vendor_id,
                    Vendor.status == VendorStatus.APPROVED
                )
            )
        )
        vendor = vendor_result.scalar_one_or_none()
        if not vendor:
            raise ValueError("Vendor not found or not approved")
        
        # Verify category exists
        category_result = await self.db.execute(
            select(Category).where(Category.id == product_data.category_id)
        )
        category = category_result.scalar_one_or_none()
        if not category:
            raise ValueError("Category not found")
        
        # Create product
        db_product = Product(
            vendor_id=vendor_id,
            name=product_data.name,
            description=product_data.description,
            image_url=product_data.image_url,
            category_id=product_data.category_id,
            mrp=product_data.mrp,
            selling_price=product_data.selling_price,
            unit=product_data.unit,
            stock_quantity=product_data.stock_quantity,
            low_stock_threshold=product_data.low_stock_threshold,
            is_active=product_data.is_active,
            barcode=product_data.barcode,
            expiry_date=product_data.expiry_date,
        )
        
        self.db.add(db_product)
        await self.db.flush()
        await self.db.refresh(db_product)
        
        return db_product
    
    async def get_product_by_id(self, product_id: uuid.UUID) -> Optional[Product]:
        """
        Get product by ID with vendor and category info.
        
        Args:
            product_id: The product ID
            
        Returns:
            Product object or None
        """
        result = await self.db.execute(
            select(Product)
            .options(
                selectinload(Product.vendor),
                selectinload(Product.category)
            )
            .where(Product.id == product_id)
        )
        return result.scalar_one_or_none()
    
    async def get_products_by_vendor(
        self,
        vendor_id: uuid.UUID,
        filters: Optional[Dict[str, Any]] = None
    ) -> tuple[List[Product], int]:
        """
        Get products by vendor with optional filters.
        
        Args:
            vendor_id: The vendor ID
            filters: Optional filters (is_active, in_stock, category_id, etc.)
            
        Returns:
            Tuple of (products list, total count)
        """
        filters = filters or {}
        
        query = select(Product).where(Product.vendor_id == vendor_id)
        count_query = select(func.count(Product.id)).where(Product.vendor_id == vendor_id)
        
        # Apply filters
        if filters.get("is_active") is not None:
            query = query.where(Product.is_active == filters["is_active"])
            count_query = count_query.where(Product.is_active == filters["is_active"])
        
        if filters.get("in_stock") is True:
            query = query.where(Product.stock_quantity > 0)
            count_query = count_query.where(Product.stock_quantity > 0)
        elif filters.get("in_stock") is False:
            query = query.where(Product.stock_quantity == 0)
            count_query = count_query.where(Product.stock_quantity == 0)
        
        if filters.get("category_id"):
            query = query.where(Product.category_id == filters["category_id"])
            count_query = count_query.where(Product.category_id == filters["category_id"])
        
        if filters.get("low_stock") is True:
            query = query.where(
                Product.stock_quantity <= Product.low_stock_threshold
            )
            count_query = count_query.where(
                Product.stock_quantity <= Product.low_stock_threshold
            )
        
        # Sorting
        sort_by = filters.get("sort_by", "created_at")
        sort_order = filters.get("sort_order", "desc")
        
        if sort_by == "price":
            sort_column = Product.selling_price
        elif sort_by == "name":
            sort_column = Product.name
        elif sort_by == "stock":
            sort_column = Product.stock_quantity
        else:
            sort_column = Product.created_at
        
        if sort_order == "asc":
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))
        
        # Pagination
        page = filters.get("page", 1)
        page_size = filters.get("page_size", 20)
        offset = (page - 1) * page_size
        
        query = query.offset(offset).limit(page_size)
        
        # Execute queries
        result = await self.db.execute(query)
        products = result.scalars().all()
        
        count_result = await self.db.execute(count_query)
        total = count_result.scalar()
        
        return list(products), total
    
    async def update_product(
        self,
        product_id: uuid.UUID,
        update_data: ProductUpdate,
        vendor_id: Optional[uuid.UUID] = None
    ) -> Optional[Product]:
        """
        Update a product.
        
        Args:
            product_id: The product ID
            update_data: Product update data
            vendor_id: Optional vendor ID for ownership check
            
        Returns:
            Updated Product object or None
        """
        product = await self.get_product_by_id(product_id)
        if not product:
            return None
        
        # Check ownership if vendor_id provided
        if vendor_id and product.vendor_id != vendor_id:
            raise PermissionError("Not authorized to update this product")
        
        # Update fields
        update_dict = update_data.model_dump(exclude_unset=True)
        
        for field, value in update_dict.items():
            if field != "variants":  # Handle variants separately if needed
                setattr(product, field, value)
        
        product.updated_at = datetime.utcnow()
        
        self.db.add(product)
        await self.db.flush()
        await self.db.refresh(product)
        
        return product
    
    async def delete_product(
        self,
        product_id: uuid.UUID,
        vendor_id: Optional[uuid.UUID] = None
    ) -> bool:
        """
        Soft delete a product (set is_active to False).
        
        Args:
            product_id: The product ID
            vendor_id: Optional vendor ID for ownership check
            
        Returns:
            True if deleted, False if not found
        """
        product = await self.get_product_by_id(product_id)
        if not product:
            return False
        
        # Check ownership if vendor_id provided
        if vendor_id and product.vendor_id != vendor_id:
            raise PermissionError("Not authorized to delete this product")
        
        # Soft delete
        product.is_active = False
        product.updated_at = datetime.utcnow()
        
        self.db.add(product)
        await self.db.flush()
        
        return True
    
    async def update_stock(
        self,
        product_id: uuid.UUID,
        quantity: int,
        vendor_id: Optional[uuid.UUID] = None
    ) -> Optional[Product]:
        """
        Update product stock quantity.
        
        Args:
            product_id: The product ID
            quantity: New stock quantity
            vendor_id: Optional vendor ID for ownership check
            
        Returns:
            Updated Product object or None
        """
        product = await self.get_product_by_id(product_id)
        if not product:
            return None
        
        # Check ownership if vendor_id provided
        if vendor_id and product.vendor_id != vendor_id:
            raise PermissionError("Not authorized to update this product")
        
        if quantity < 0:
            raise ValueError("Stock quantity cannot be negative")
        
        product.stock_quantity = quantity
        product.updated_at = datetime.utcnow()
        
        self.db.add(product)
        await self.db.flush()
        await self.db.refresh(product)
        
        return product
    
    async def toggle_active(
        self,
        product_id: uuid.UUID,
        vendor_id: Optional[uuid.UUID] = None
    ) -> Optional[Product]:
        """
        Toggle product active status.
        
        Args:
            product_id: The product ID
            vendor_id: Optional vendor ID for ownership check
            
        Returns:
            Updated Product object or None
        """
        product = await self.get_product_by_id(product_id)
        if not product:
            return None
        
        # Check ownership if vendor_id provided
        if vendor_id and product.vendor_id != vendor_id:
            raise PermissionError("Not authorized to update this product")
        
        product.is_active = not product.is_active
        product.updated_at = datetime.utcnow()
        
        self.db.add(product)
        await self.db.flush()
        await self.db.refresh(product)
        
        return product
    
    def _haversine_distance(
        self,
        lat1: float,
        lng1: float,
        lat2: float,
        lng2: float
    ) -> float:
        """
        Calculate the great circle distance between two points on earth.
        
        Args:
            lat1, lng1: First point coordinates
            lat2, lng2: Second point coordinates
            
        Returns:
            Distance in kilometers
        """
        # Convert decimal degrees to radians
        lat1, lng1, lat2, lng2 = map(radians, [lat1, lng1, lat2, lng2])
        
        # Haversine formula
        dlat = lat2 - lat1
        dlng = lng2 - lng1
        a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlng / 2) ** 2
        c = 2 * asin(sqrt(a))
        r = 6371  # Radius of earth in kilometers
        
        return c * r
    
    async def search_products(
        self,
        query: Optional[str] = None,
        lat: Optional[float] = None,
        lng: Optional[float] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> tuple[List[Product], int]:
        """
        Search products with optional geo-location filtering.
        
        Args:
            query: Search query string
            lat: Latitude for geo search
            lng: Longitude for geo search
            filters: Additional filters
            
        Returns:
            Tuple of (products list, total count)
        """
        filters = filters or {}
        
        # Build base query with vendor join for geo filtering
        base_query = select(Product).join(Vendor, Product.vendor_id == Vendor.id)
        count_query = select(func.count(Product.id)).join(Vendor, Product.vendor_id == Vendor.id)
        
        # Only show active products from approved vendors
        base_query = base_query.where(
            and_(
                Product.is_active == True,
                Vendor.status == VendorStatus.APPROVED
            )
        )
        count_query = count_query.where(
            and_(
                Product.is_active == True,
                Vendor.status == VendorStatus.APPROVED
            )
        )
        
        # Text search
        if query:
            search_filter = or_(
                Product.name.ilike(f"%{query}%"),
                Product.description.ilike(f"%{query}%"),
                Product.barcode == query
            )
            base_query = base_query.where(search_filter)
            count_query = count_query.where(search_filter)
        
        # Category filter
        if filters.get("category_id"):
            base_query = base_query.where(Product.category_id == filters["category_id"])
            count_query = count_query.where(Product.category_id == filters["category_id"])
        
        # Price range filter
        if filters.get("min_price") is not None:
            base_query = base_query.where(Product.selling_price >= filters["min_price"])
            count_query = count_query.where(Product.selling_price >= filters["min_price"])
        
        if filters.get("max_price") is not None:
            base_query = base_query.where(Product.selling_price <= filters["max_price"])
            count_query = count_query.where(Product.selling_price <= filters["max_price"])
        
        # In stock filter
        if filters.get("in_stock") is True:
            base_query = base_query.where(Product.stock_quantity > 0)
            count_query = count_query.where(Product.stock_quantity > 0)
        
        # Vendor filter
        if filters.get("vendor_id"):
            base_query = base_query.where(Product.vendor_id == filters["vendor_id"])
            count_query = count_query.where(Product.vendor_id == filters["vendor_id"])
        
        # Get all results for geo filtering
        result = await self.db.execute(base_query)
        products = result.scalars().all()
        
        # Apply geo filtering if coordinates provided
        if lat is not None and lng is not None:
            radius_km = filters.get("radius_km", 5.0)
            
            filtered_products = []
            for product in products:
                # Get vendor coordinates
                vendor_result = await self.db.execute(
                    select(Vendor).where(Vendor.id == product.vendor_id)
                )
                vendor = vendor_result.scalar_one_or_none()
                
                if vendor:
                    distance = self._haversine_distance(
                        lat, lng,
                        float(vendor.latitude), float(vendor.longitude)
                    )
                    if distance <= radius_km:
                        # Attach distance to product for sorting
                        product.distance_km = Decimal(str(round(distance, 2)))
                        filtered_products.append(product)
            
            products = filtered_products
        
        # Sorting
        sort_by = filters.get("sort_by", "relevance")
        
        if sort_by == "price_asc":
            products = sorted(products, key=lambda p: p.selling_price)
        elif sort_by == "price_desc":
            products = sorted(products, key=lambda p: p.selling_price, reverse=True)
        elif sort_by == "distance" and lat is not None and lng is not None:
            products = sorted(products, key=lambda p: getattr(p, 'distance_km', Decimal('999999')))
        elif sort_by == "newest":
            products = sorted(products, key=lambda p: p.created_at, reverse=True)
        else:  # relevance - default sorting
            if query:
                # Sort by name similarity to query
                products = sorted(
                    products,
                    key=lambda p: (
                        0 if query.lower() in p.name.lower() else 1,
                        p.name.lower()
                    )
                )
        
        # Pagination
        total = len(products)
        page = filters.get("page", 1)
        page_size = filters.get("page_size", 20)
        offset = (page - 1) * page_size
        
        paginated_products = products[offset:offset + page_size]
        
        return paginated_products, total
    
    async def get_products_by_category(
        self,
        category_id: uuid.UUID,
        filters: Optional[Dict[str, Any]] = None
    ) -> tuple[List[Product], int]:
        """
        Get products by category.
        
        Args:
            category_id: The category ID
            filters: Optional filters
            
        Returns:
            Tuple of (products list, total count)
        """
        filters = filters or {}
        filters["category_id"] = category_id
        
        return await self.search_products(filters=filters)
    
    async def compare_products(
        self,
        product_name: str,
        lat: Optional[float] = None,
        lng: Optional[float] = None,
        radius_km: float = 5.0
    ) -> List[Dict[str, Any]]:
        """
        Compare prices for a product across vendors.
        
        Args:
            product_name: Product name to search for
            lat: Latitude for geo search
            lng: Longitude for geo search
            radius_km: Search radius in kilometers
            
        Returns:
            List of product comparison items
        """
        # Search for products with similar names
        products, _ = await self.search_products(
            query=product_name,
            lat=lat,
            lng=lng,
            filters={"radius_km": radius_km, "in_stock": True}
        )
        
        comparison_results = []
        
        for product in products:
            # Get vendor info
            vendor_result = await self.db.execute(
                select(Vendor).where(Vendor.id == product.vendor_id)
            )
            vendor = vendor_result.scalar_one_or_none()
            
            if vendor:
                distance = getattr(product, 'distance_km', None)
                
                comparison_results.append({
                    "product_id": product.id,
                    "name": product.name,
                    "vendor_id": vendor.id,
                    "vendor_name": vendor.business_name,
                    "vendor_rating": vendor.avg_rating,
                    "distance_km": distance,
                    "selling_price": product.selling_price,
                    "mrp": product.mrp,
                    "discount_percent": product.discount_percentage,
                    "in_stock": product.stock_quantity > 0,
                })
        
        # Sort by price (lowest first)
        comparison_results.sort(key=lambda x: x["selling_price"])
        
        return comparison_results
    
    async def bulk_upload(
        self,
        vendor_id: uuid.UUID,
        products_data: List[ProductBulkUploadItem]
    ) -> Dict[str, Any]:
        """
        Bulk upload products from CSV/Excel.
        
        Args:
            vendor_id: The vendor ID
            products_data: List of product data
            
        Returns:
            Upload result with counts and errors
        """
        # Verify vendor exists and is approved
        vendor_result = await self.db.execute(
            select(Vendor).where(
                and_(
                    Vendor.id == vendor_id,
                    Vendor.status == VendorStatus.APPROVED
                )
            )
        )
        vendor = vendor_result.scalar_one_or_none()
        if not vendor:
            raise ValueError("Vendor not found or not approved")
        
        created_count = 0
        errors = []
        
        for idx, item in enumerate(products_data):
            try:
                # Verify category exists
                category_result = await self.db.execute(
                    select(Category).where(Category.id == item.category_id)
                )
                category = category_result.scalar_one_or_none()
                if not category:
                    errors.append({
                        "row": idx + 1,
                        "error": f"Category not found: {item.category_id}"
                    })
                    continue
                
                # Check for duplicate barcode if provided
                if item.barcode:
                    existing = await self.db.execute(
                        select(Product).where(Product.barcode == item.barcode)
                    )
                    if existing.scalar_one_or_none():
                        errors.append({
                            "row": idx + 1,
                            "error": f"Barcode already exists: {item.barcode}"
                        })
                        continue
                
                # Create product
                db_product = Product(
                    vendor_id=vendor_id,
                    name=item.name,
                    description=item.description,
                    image_url="",  # Default empty, should be updated later
                    category_id=item.category_id,
                    mrp=item.mrp,
                    selling_price=item.selling_price,
                    unit=item.unit,
                    stock_quantity=item.stock_quantity,
                    barcode=item.barcode,
                )
                
                self.db.add(db_product)
                created_count += 1
                
            except Exception as e:
                errors.append({
                    "row": idx + 1,
                    "error": str(e)
                })
        
        await self.db.flush()
        
        return {
            "total": len(products_data),
            "created": created_count,
            "errors": errors,
            "error_report_url": None  # Could generate a CSV with errors
        }
    
    async def check_low_stock(
        self,
        vendor_id: uuid.UUID
    ) -> List[Product]:
        """
        Get products with low stock for a vendor.
        
        Args:
            vendor_id: The vendor ID
            
        Returns:
            List of products with low stock
        """
        result = await self.db.execute(
            select(Product).where(
                and_(
                    Product.vendor_id == vendor_id,
                    Product.is_active == True,
                    Product.stock_quantity <= Product.low_stock_threshold
                )
            ).order_by(asc(Product.stock_quantity))
        )
        
        return list(result.scalars().all())
    
    async def get_nearby_products(
        self,
        lat: float,
        lng: float,
        radius_km: float = 5.0,
        filters: Optional[Dict[str, Any]] = None
    ) -> tuple[List[Product], int]:
        """
        Get products from nearby vendors.
        
        Args:
            lat: Latitude
            lng: Longitude
            radius_km: Search radius
            filters: Additional filters
            
        Returns:
            Tuple of (products list, total count)
        """
        filters = filters or {}
        filters["radius_km"] = radius_km
        
        return await self.search_products(
            lat=lat,
            lng=lng,
            filters=filters
        )
