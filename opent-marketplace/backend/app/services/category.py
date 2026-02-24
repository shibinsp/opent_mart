"""
Category service for business logic.
"""
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any

from sqlalchemy import select, and_, func, asc, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.category import Category
from app.models.product import Product
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:
    """Service class for category-related operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_all_categories(
        self,
        include_inactive: bool = False,
        parent_id: Optional[uuid.UUID] = None
    ) -> List[Category]:
        """
        Get all categories.
        
        Args:
            include_inactive: Whether to include inactive categories
            parent_id: Filter by parent category (None for root categories)
            
        Returns:
            List of Category objects
        """
        query = select(Category)
        
        if not include_inactive:
            query = query.where(Category.is_active == True)
        
        if parent_id is not None:
            query = query.where(Category.parent_id == parent_id)
        else:
            # Get root categories (parent_id is None)
            query = query.where(Category.parent_id.is_(None))
        
        query = query.order_by(asc(Category.sort_order), asc(Category.name))
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_category_by_id(
        self,
        category_id: uuid.UUID,
        include_children: bool = False
    ) -> Optional[Category]:
        """
        Get category by ID.
        
        Args:
            category_id: The category ID
            include_children: Whether to load children
            
        Returns:
            Category object or None
        """
        query = select(Category).where(Category.id == category_id)
        
        if include_children:
            query = query.options(selectinload(Category.children))
        
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def get_category_by_slug(self, slug: str) -> Optional[Category]:
        """
        Get category by slug.
        
        Args:
            slug: The category slug
            
        Returns:
            Category object or None
        """
        result = await self.db.execute(
            select(Category).where(Category.slug == slug)
        )
        return result.scalar_one_or_none()
    
    async def get_category_tree(
        self,
        include_inactive: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Get hierarchical category tree.
        
        Args:
            include_inactive: Whether to include inactive categories
            
        Returns:
            List of category tree nodes
        """
        # Get all categories
        query = select(Category)
        if not include_inactive:
            query = query.where(Category.is_active == True)
        
        query = query.order_by(asc(Category.sort_order), asc(Category.name))
        
        result = await self.db.execute(query)
        all_categories = result.scalars().all()
        
        # Build tree structure
        category_map = {cat.id: cat for cat in all_categories}
        tree = []
        
        for category in all_categories:
            # Count products in this category
            product_count = await self._get_product_count(category.id)
            
            node = {
                "id": category.id,
                "name": category.name,
                "slug": category.slug,
                "description": category.description,
                "image_url": category.image_url,
                "sort_order": category.sort_order,
                "is_active": category.is_active,
                "parent_id": category.parent_id,
                "product_count": product_count,
                "children": []
            }
            
            if category.parent_id is None:
                tree.append(node)
            else:
                parent = category_map.get(category.parent_id)
                if parent:
                    # Find parent in tree and add child
                    for root_node in tree:
                        if self._add_child_to_node(root_node, category, node):
                            break
        
        return tree
    
    def _add_child_to_node(
        self,
        node: Dict[str, Any],
        category: Category,
        child_node: Dict[str, Any]
    ) -> bool:
        """
        Recursively add child node to parent in tree.
        
        Args:
            node: Current tree node
            category: Category to add
            child_node: Child node data
            
        Returns:
            True if added, False otherwise
        """
        if node["id"] == category.parent_id:
            node["children"].append(child_node)
            return True
        
        for child in node["children"]:
            if self._add_child_to_node(child, category, child_node):
                return True
        
        return False
    
    async def _get_product_count(self, category_id: uuid.UUID) -> int:
        """
        Get product count for a category.
        
        Args:
            category_id: The category ID
            
        Returns:
            Number of products in category
        """
        result = await self.db.execute(
            select(func.count(Product.id)).where(
                and_(
                    Product.category_id == category_id,
                    Product.is_active == True
                )
            )
        )
        return result.scalar() or 0
    
    async def create_category(self, data: CategoryCreate) -> Category:
        """
        Create a new category.
        
        Args:
            data: Category creation data
            
        Returns:
            Created Category object
        """
        # Generate slug from name if not provided
        slug = self._generate_slug(data.name)
        
        # Check if slug already exists
        existing = await self.get_category_by_slug(slug)
        if existing:
            # Append number to make unique
            base_slug = slug
            counter = 1
            while existing:
                slug = f"{base_slug}-{counter}"
                existing = await self.get_category_by_slug(slug)
                counter += 1
        
        # Validate parent if provided
        if data.parent_id:
            parent = await self.get_category_by_id(data.parent_id)
            if not parent:
                raise ValueError("Parent category not found")
        
        db_category = Category(
            name=data.name,
            slug=slug,
            description=data.description,
            image_url=data.image_url,
            parent_id=data.parent_id,
            sort_order=data.sort_order,
            is_active=data.is_active,
        )
        
        self.db.add(db_category)
        await self.db.flush()
        await self.db.refresh(db_category)
        
        return db_category
    
    def _generate_slug(self, name: str) -> str:
        """
        Generate URL-friendly slug from name.
        
        Args:
            name: Category name
            
        Returns:
            URL slug
        """
        import re
        # Convert to lowercase and replace spaces/special chars with hyphens
        slug = name.lower().strip()
        slug = re.sub(r'[^\w\s-]', '', slug)
        slug = re.sub(r'[-\s]+', '-', slug)
        return slug[:100]  # Limit length
    
    async def update_category(
        self,
        category_id: uuid.UUID,
        data: CategoryUpdate
    ) -> Optional[Category]:
        """
        Update a category.
        
        Args:
            category_id: The category ID
            data: Category update data
            
        Returns:
            Updated Category object or None
        """
        category = await self.get_category_by_id(category_id)
        if not category:
            return None
        
        update_dict = data.model_dump(exclude_unset=True)
        
        # Handle slug update if name changed
        if "name" in update_dict and "slug" not in update_dict:
            new_slug = self._generate_slug(update_dict["name"])
            # Check if new slug exists (excluding current category)
            existing = await self.db.execute(
                select(Category).where(
                    and_(
                        Category.slug == new_slug,
                        Category.id != category_id
                    )
                )
            )
            if not existing.scalar_one_or_none():
                update_dict["slug"] = new_slug
        
        # Validate parent if provided
        if "parent_id" in update_dict and update_dict["parent_id"]:
            if update_dict["parent_id"] == category_id:
                raise ValueError("Category cannot be its own parent")
            
            parent = await self.get_category_by_id(update_dict["parent_id"])
            if not parent:
                raise ValueError("Parent category not found")
            
            # Check for circular reference
            if await self._is_descendant(update_dict["parent_id"], category_id):
                raise ValueError("Cannot set a descendant as parent")
        
        for field, value in update_dict.items():
            setattr(category, field, value)
        
        category.updated_at = datetime.utcnow()
        
        self.db.add(category)
        await self.db.flush()
        await self.db.refresh(category)
        
        return category
    
    async def _is_descendant(
        self,
        potential_descendant_id: uuid.UUID,
        ancestor_id: uuid.UUID
    ) -> bool:
        """
        Check if potential_descendant is actually a descendant of ancestor.
        
        Args:
            potential_descendant_id: ID to check
            ancestor_id: Ancestor ID
            
        Returns:
            True if potential_descendant is a descendant
        """
        category = await self.get_category_by_id(potential_descendant_id)
        if not category:
            return False
        
        current_id = category.parent_id
        visited = set()
        
        while current_id:
            if current_id == ancestor_id:
                return True
            if current_id in visited:
                break  # Circular reference detected
            visited.add(current_id)
            
            parent = await self.get_category_by_id(current_id)
            if not parent:
                break
            current_id = parent.parent_id
        
        return False
    
    async def delete_category(self, category_id: uuid.UUID) -> bool:
        """
        Delete a category.
        
        Args:
            category_id: The category ID
            
        Returns:
            True if deleted, False if not found
        """
        category = await self.get_category_by_id(category_id, include_children=True)
        if not category:
            return False
        
        # Check if category has children
        if hasattr(category, 'children') and category.children:
            raise ValueError("Cannot delete category with subcategories")
        
        # Check if category has products
        product_count = await self._get_product_count(category_id)
        if product_count > 0:
            raise ValueError("Cannot delete category with products")
        
        await self.db.delete(category)
        await self.db.flush()
        
        return True
    
    async def get_category_products(
        self,
        category_id: uuid.UUID,
        include_subcategories: bool = True,
        filters: Optional[Dict[str, Any]] = None
    ) -> tuple[List[Product], int]:
        """
        Get products in a category.
        
        Args:
            category_id: The category ID
            include_subcategories: Whether to include products from subcategories
            filters: Optional filters
            
        Returns:
            Tuple of (products list, total count)
        """
        filters = filters or {}
        
        # Get category IDs to include
        category_ids = [category_id]
        
        if include_subcategories:
            # Get all subcategories
            subcategory_ids = await self._get_subcategory_ids(category_id)
            category_ids.extend(subcategory_ids)
        
        # Build query
        query = select(Product).where(
            and_(
                Product.category_id.in_(category_ids),
                Product.is_active == True
            )
        )
        count_query = select(func.count(Product.id)).where(
            and_(
                Product.category_id.in_(category_ids),
                Product.is_active == True
            )
        )
        
        # Apply filters
        if filters.get("in_stock") is True:
            query = query.where(Product.stock_quantity > 0)
            count_query = count_query.where(Product.stock_quantity > 0)
        
        if filters.get("min_price") is not None:
            query = query.where(Product.selling_price >= filters["min_price"])
            count_query = count_query.where(Product.selling_price >= filters["min_price"])
        
        if filters.get("max_price") is not None:
            query = query.where(Product.selling_price <= filters["max_price"])
            count_query = count_query.where(Product.selling_price <= filters["max_price"])
        
        # Sorting
        sort_by = filters.get("sort_by", "name")
        sort_order = filters.get("sort_order", "asc")
        
        if sort_by == "price":
            sort_column = Product.selling_price
        elif sort_by == "created":
            sort_column = Product.created_at
        else:
            sort_column = Product.name
        
        if sort_order == "desc":
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(asc(sort_column))
        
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
    
    async def _get_subcategory_ids(
        self,
        parent_id: uuid.UUID
    ) -> List[uuid.UUID]:
        """
        Get all subcategory IDs recursively.
        
        Args:
            parent_id: Parent category ID
            
        Returns:
            List of subcategory IDs
        """
        subcategory_ids = []
        
        result = await self.db.execute(
            select(Category).where(Category.parent_id == parent_id)
        )
        children = result.scalars().all()
        
        for child in children:
            subcategory_ids.append(child.id)
            # Recursively get grandchildren
            grandchildren = await self._get_subcategory_ids(child.id)
            subcategory_ids.extend(grandchildren)
        
        return subcategory_ids
    
    async def get_category_breadcrumb(
        self,
        category_id: uuid.UUID
    ) -> List[Dict[str, Any]]:
        """
        Get breadcrumb path for a category.
        
        Args:
            category_id: The category ID
            
        Returns:
            List of category breadcrumbs from root to current
        """
        breadcrumb = []
        current_id = category_id
        visited = set()
        
        while current_id and current_id not in visited:
            visited.add(current_id)
            category = await self.get_category_by_id(current_id)
            
            if not category:
                break
            
            breadcrumb.insert(0, {
                "id": category.id,
                "name": category.name,
                "slug": category.slug
            })
            
            current_id = category.parent_id
        
        return breadcrumb
