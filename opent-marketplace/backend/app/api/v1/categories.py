"""
Category API endpoints for Opent hyperlocal marketplace.
"""
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    get_db_session,
    get_current_user,
    get_current_admin_user,
)
from app.models.user import User
from app.schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryListResponse,
    CategoryTreeResponse,
)
from app.schemas.product import ProductListResponse
from app.services.category import CategoryService
from app.services.product import ProductService

router = APIRouter()


@router.get("/categories", response_model=CategoryListResponse)
async def list_categories(
    include_inactive: bool = Query(False, description="Include inactive categories"),
    parent_id: Optional[UUID] = Query(None, description="Filter by parent category"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db_session),
):
    """
    List all categories.
    
    Query Parameters:
        - include_inactive: Include inactive categories (default: false)
        - parent_id: Filter by parent category (null for root categories)
        - page: Page number (default: 1)
        - page_size: Items per page (default: 50, max: 100)
    """
    category_service = CategoryService(db)
    
    categories = await category_service.get_all_categories(
        include_inactive=include_inactive,
        parent_id=parent_id
    )
    
    # Manual pagination since service returns all
    total = len(categories)
    pages = (total + page_size - 1) // page_size
    offset = (page - 1) * page_size
    paginated_categories = categories[offset:offset + page_size]
    
    return CategoryListResponse(
        items=paginated_categories,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get("/categories/tree", response_model=list[CategoryTreeResponse])
async def get_category_tree(
    include_inactive: bool = Query(False, description="Include inactive categories"),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get hierarchical category tree.
    
    Returns a nested structure of categories with their children.
    """
    category_service = CategoryService(db)
    
    tree = await category_service.get_category_tree(
        include_inactive=include_inactive
    )
    
    return tree


@router.get("/categories/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: UUID,
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get category by ID.
    """
    category_service = CategoryService(db)
    category = await category_service.get_category_by_id(
        category_id=category_id,
        include_children=True
    )
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
    
    return category


@router.get("/categories/{category_id}/products", response_model=ProductListResponse)
async def get_category_products(
    category_id: UUID,
    include_subcategories: bool = Query(True, description="Include products from subcategories"),
    in_stock: Optional[bool] = Query(None, description="Filter by stock status"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price"),
    sort_by: str = Query("name", pattern=r"^(name|price|created)$"),
    sort_order: str = Query("asc", pattern=r"^(asc|desc)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get products in a category.
    
    Query Parameters:
        - include_subcategories: Include products from subcategories (default: true)
        - in_stock: Filter by stock status
        - min_price: Minimum price filter
        - max_price: Maximum price filter
        - sort_by: Sort field (name, price, created)
        - sort_order: Sort direction (asc, desc)
        - page: Page number
        - page_size: Items per page
    """
    category_service = CategoryService(db)
    
    # Verify category exists
    category = await category_service.get_category_by_id(category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
    
    # Build filters
    filters = {
        "in_stock": in_stock,
        "min_price": min_price,
        "max_price": max_price,
        "sort_by": sort_by,
        "sort_order": sort_order,
        "page": page,
        "page_size": page_size,
    }
    
    # Remove None values
    filters = {k: v for k, v in filters.items() if v is not None}
    
    products, total = await category_service.get_category_products(
        category_id=category_id,
        include_subcategories=include_subcategories,
        filters=filters
    )
    
    pages = (total + page_size - 1) // page_size
    
    return ProductListResponse(
        items=products,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get("/categories/slug/{slug}", response_model=CategoryResponse)
async def get_category_by_slug(
    slug: str,
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get category by slug.
    """
    category_service = CategoryService(db)
    category = await category_service.get_category_by_slug(slug)
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
    
    return category


@router.get("/categories/{category_id}/breadcrumb")
async def get_category_breadcrumb(
    category_id: UUID,
    db: AsyncSession = Depends(get_db_session),
):
    """
    Get breadcrumb path for a category.
    
    Returns the path from root to the specified category.
    """
    category_service = CategoryService(db)
    
    # Verify category exists
    category = await category_service.get_category_by_id(category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
    
    breadcrumb = await category_service.get_category_breadcrumb(category_id)
    
    return {
        "breadcrumb": breadcrumb,
    }


# Admin-only endpoints

@router.post("/categories", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Create a new category (admin only).
    """
    category_service = CategoryService(db)
    
    try:
        category = await category_service.create_category(data=category_data)
        return category
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.put("/categories/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: UUID,
    category_data: CategoryUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update a category (admin only).
    """
    category_service = CategoryService(db)
    
    try:
        category = await category_service.update_category(
            category_id=category_id,
            data=category_data
        )
        
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )
        
        return category
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: UUID,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Delete a category (admin only).
    
    Cannot delete categories with subcategories or products.
    """
    category_service = CategoryService(db)
    
    try:
        deleted = await category_service.delete_category(category_id=category_id)
        
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
