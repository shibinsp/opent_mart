"""
Product API endpoints for Opent hyperlocal marketplace.
"""
from decimal import Decimal
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    get_db_session,
    get_current_user,
    get_current_verified_user,
    get_optional_user,
)
from app.models.user import User
from app.models.vendor import Vendor
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
    ProductFilterParams,
    ProductStockUpdate,
    ProductAvailabilityUpdate,
    ProductBulkUploadRequest,
    ProductBulkUploadResponse,
    ProductCompareResponse,
    ProductCompareItem,
)
from app.services.product import ProductService

router = APIRouter()


async def get_vendor_for_current_user(
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db_session),
) -> Vendor:
    """
    Get vendor profile for the current authenticated user.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Vendor object
        
    Raises:
        HTTPException: If user is not a vendor
    """
    if not current_user.vendor_profile:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not a vendor",
        )
    return current_user.vendor_profile


@router.get("/products", response_model=ProductListResponse)
async def list_products(
    filters: ProductFilterParams = Depends(),
    db: AsyncSession = Depends(get_db_session),
):
    """
    List products with filters and search.
    
    Query Parameters:
        - lat: Latitude for geo search
        - lng: Longitude for geo search
        - radius_km: Search radius (default: 5)
        - vendor_id: Filter by vendor
        - category_id: Filter by category
        - query: Search query
        - min_price: Minimum price
        - max_price: Maximum price
        - in_stock: Only show in-stock items
        - sort_by: Sort order (relevance, price_asc, price_desc, rating, distance, newest)
        - page: Page number (default: 1)
        - page_size: Items per page (default: 20, max: 100)
    """
    product_service = ProductService(db)
    
    # Convert filters to dict for service
    filter_dict = {
        "vendor_id": filters.vendor_id,
        "category_id": filters.category_id,
        "min_price": filters.min_price,
        "max_price": filters.max_price,
        "in_stock": filters.in_stock,
        "is_active": filters.is_active,
        "sort_by": filters.sort_by,
        "page": filters.page,
        "page_size": filters.page_size,
    }
    
    # Remove None values
    filter_dict = {k: v for k, v in filter_dict.items() if v is not None}
    
    products, total = await product_service.search_products(
        query=filters.query,
        lat=float(filters.lat) if filters.lat else None,
        lng=float(filters.lng) if filters.lng else None,
        filters=filter_dict
    )
    
    # Calculate pagination
    pages = (total + filters.page_size - 1) // filters.page_size
    
    return ProductListResponse(
        items=products,
        total=total,
        page=filters.page,
        page_size=filters.page_size,
        pages=pages,
    )


@router.get("/products/search", response_model=ProductListResponse)
async def search_products(
    q: str = Query(..., min_length=2, max_length=100, description="Search query"),
    lat: Optional[Decimal] = Query(None, ge=-90, le=90, description="Latitude"),
    lng: Optional[Decimal] = Query(None, ge=-180, le=180, description="Longitude"),
    radius_km: Decimal = Query(Decimal("5.00"), ge=Decimal("0.5"), le=Decimal("50.00")),
    category_id: Optional[UUID] = None,
    min_price: Optional[Decimal] = None,
    max_price: Optional[Decimal] = None,
    in_stock: Optional[bool] = None,
    sort_by: str = Query("relevance", pattern=r"^(relevance|price_asc|price_desc|rating|distance|newest)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Search products by query string with optional geo-location.
    """
    product_service = ProductService(db)
    
    filter_dict = {
        "category_id": category_id,
        "min_price": min_price,
        "max_price": max_price,
        "in_stock": in_stock,
        "sort_by": sort_by,
        "page": page,
        "page_size": page_size,
        "radius_km": float(radius_km),
    }
    
    # Remove None values
    filter_dict = {k: v for k, v in filter_dict.items() if v is not None}
    
    products, total = await product_service.search_products(
        query=q,
        lat=float(lat) if lat else None,
        lng=float(lng) if lng else None,
        filters=filter_dict
    )
    
    pages = (total + page_size - 1) // page_size
    
    return ProductListResponse(
        items=products,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: UUID,
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get product by ID.
    """
    product_service = ProductService(db)
    product = await product_service.get_product_by_id(product_id)
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    
    return product


@router.get("/products/compare", response_model=ProductCompareResponse)
async def compare_products(
    name: str = Query(..., min_length=2, max_length=200, description="Product name to compare"),
    lat: Optional[Decimal] = Query(None, ge=-90, le=90, description="Latitude"),
    lng: Optional[Decimal] = Query(None, ge=-180, le=180, description="Longitude"),
    radius_km: Decimal = Query(Decimal("5.00"), ge=Decimal("0.5"), le=Decimal("50.00")),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Compare prices for a product across vendors.
    """
    product_service = ProductService(db)
    
    results = await product_service.compare_products(
        product_name=name,
        lat=float(lat) if lat else None,
        lng=float(lng) if lng else None,
        radius_km=float(radius_km)
    )
    
    # Convert to schema
    compare_items = [
        ProductCompareItem(
            product_id=item["product_id"],
            name=item["name"],
            vendor_id=item["vendor_id"],
            vendor_name=item["vendor_name"],
            vendor_rating=item["vendor_rating"],
            distance_km=item["distance_km"] or Decimal("0"),
            selling_price=item["selling_price"],
            mrp=item["mrp"],
            discount_percent=item["discount_percent"],
            in_stock=item["in_stock"],
        )
        for item in results
    ]
    
    return ProductCompareResponse(
        query=name,
        results=compare_items,
    )


@router.get("/products/nearby", response_model=ProductListResponse)
async def get_nearby_products(
    lat: Decimal = Query(..., ge=-90, le=90, description="Latitude"),
    lng: Decimal = Query(..., ge=-180, le=180, description="Longitude"),
    radius_km: Decimal = Query(Decimal("5.00"), ge=Decimal("0.5"), le=Decimal("50.00")),
    category_id: Optional[UUID] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get products from nearby vendors.
    """
    product_service = ProductService(db)
    
    filter_dict = {
        "category_id": category_id,
        "page": page,
        "page_size": page_size,
    }
    
    if category_id:
        filter_dict["category_id"] = category_id
    
    products, total = await product_service.get_nearby_products(
        lat=float(lat),
        lng=float(lng),
        radius_km=float(radius_km),
        filters=filter_dict
    )
    
    pages = (total + page_size - 1) // page_size
    
    return ProductListResponse(
        items=products,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


# Vendor-only endpoints

@router.post("/vendors/me/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    vendor: Vendor = Depends(get_vendor_for_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Create a new product (vendor only).
    """
    product_service = ProductService(db)
    
    try:
        product = await product_service.create_product(
            vendor_id=vendor.id,
            product_data=product_data
        )
        return product
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.put("/vendors/me/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: UUID,
    update_data: ProductUpdate,
    vendor: Vendor = Depends(get_vendor_for_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update a product (vendor only).
    """
    product_service = ProductService(db)
    
    try:
        product = await product_service.update_product(
            product_id=product_id,
            update_data=update_data,
            vendor_id=vendor.id
        )
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )
        
        return product
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete("/vendors/me/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: UUID,
    vendor: Vendor = Depends(get_vendor_for_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Delete a product (soft delete, vendor only).
    """
    product_service = ProductService(db)
    
    try:
        deleted = await product_service.delete_product(
            product_id=product_id,
            vendor_id=vendor.id
        )
        
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )


@router.patch("/vendors/me/products/{product_id}/stock", response_model=ProductResponse)
async def update_product_stock(
    product_id: UUID,
    stock_data: ProductStockUpdate,
    vendor: Vendor = Depends(get_vendor_for_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update product stock quantity (vendor only).
    """
    product_service = ProductService(db)
    
    try:
        product = await product_service.update_stock(
            product_id=product_id,
            quantity=stock_data.stock_quantity,
            vendor_id=vendor.id
        )
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )
        
        return product
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.patch("/vendors/me/products/{product_id}/active", response_model=ProductResponse)
async def toggle_product_active(
    product_id: UUID,
    availability: ProductAvailabilityUpdate,
    vendor: Vendor = Depends(get_vendor_for_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Toggle product active status (vendor only).
    
    Note: This endpoint sets the active status to the value provided.
    Use toggle_active endpoint for simple toggle.
    """
    product_service = ProductService(db)
    
    try:
        # Get current product
        product = await product_service.get_product_by_id(product_id)
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )
        
        # Check ownership
        if product.vendor_id != vendor.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this product",
            )
        
        # Update active status
        from app.schemas.product import ProductUpdate
        update_data = ProductUpdate(is_active=availability.is_active)
        
        product = await product_service.update_product(
            product_id=product_id,
            update_data=update_data,
            vendor_id=vendor.id
        )
        
        return product
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        )


@router.post("/vendors/me/products/bulk", response_model=ProductBulkUploadResponse)
async def bulk_upload_products(
    upload_data: ProductBulkUploadRequest,
    vendor: Vendor = Depends(get_vendor_for_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Bulk upload products from CSV/Excel (vendor only).
    """
    product_service = ProductService(db)
    
    try:
        result = await product_service.bulk_upload(
            vendor_id=vendor.id,
            products_data=upload_data.products
        )
        
        return ProductBulkUploadResponse(
            total=result["total"],
            created=result["created"],
            errors=result["errors"],
            error_report_url=result["error_report_url"],
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/vendors/me/products/low-stock")
async def get_low_stock_products(
    vendor: Vendor = Depends(get_vendor_for_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get products with low stock (vendor only).
    """
    product_service = ProductService(db)
    
    products = await product_service.check_low_stock(vendor_id=vendor.id)
    
    return {
        "items": products,
        "total": len(products),
    }
