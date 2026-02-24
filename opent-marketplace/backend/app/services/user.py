"""
User service for business logic.
"""
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash, verify_password
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserRegister, UserUpdate


class UserService:
    """Service class for user-related operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """Get user by ID."""
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()
    
    async def get_by_phone(self, phone: str) -> Optional[User]:
        """Get user by phone number."""
        # Clean phone number
        cleaned_phone = "".join(c for c in phone if c.isdigit())
        result = await self.db.execute(
            select(User).where(User.phone == cleaned_phone)
        )
        return result.scalar_one_or_none()
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()
    
    async def create(self, user_data: UserCreate) -> User:
        """Create a new user."""
        # Clean phone number
        phone = "".join(c for c in user_data.phone if c.isdigit())
        
        # Create user object
        db_user = User(
            phone=phone,
            email=user_data.email,
            full_name=user_data.full_name,
            avatar_url=user_data.avatar_url,
            role=user_data.role,
        )
        
        # Set password if provided
        if user_data.password:
            db_user.password_hash = get_password_hash(user_data.password)
        
        self.db.add(db_user)
        await self.db.flush()
        await self.db.refresh(db_user)
        
        return db_user
    
    async def register(self, register_data: UserRegister) -> User:
        """Register a new user."""
        # Clean phone number
        phone = "".join(c for c in register_data.phone if c.isdigit())
        
        # Create user object
        db_user = User(
            phone=phone,
            email=register_data.email,
            full_name=register_data.full_name,
            role=UserRole.CUSTOMER,
        )
        
        # Set password
        db_user.password_hash = get_password_hash(register_data.password)
        
        self.db.add(db_user)
        await self.db.flush()
        await self.db.refresh(db_user)
        
        return db_user
    
    async def update(self, user: User, update_data: UserUpdate) -> User:
        """Update an existing user."""
        update_dict = update_data.model_dump(exclude_unset=True)
        
        for field, value in update_dict.items():
            setattr(user, field, value)
        
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        
        return user
    
    async def delete(self, user: User) -> None:
        """Soft delete a user (deactivate)."""
        user.is_active = False
        self.db.add(user)
        await self.db.flush()
    
    async def authenticate(self, phone: str, password: str) -> Optional[User]:
        """Authenticate a user with phone and password."""
        user = await self.get_by_phone(phone)
        
        if not user:
            return None
        
        if not user.password_hash:
            return None
        
        if not verify_password(password, user.password_hash):
            return None
        
        return user
    
    async def change_password(self, user: User, new_password: str) -> None:
        """Change user password."""
        user.password_hash = get_password_hash(new_password)
        self.db.add(user)
        await self.db.flush()
    
    async def is_phone_taken(self, phone: str) -> bool:
        """Check if phone number is already registered."""
        user = await self.get_by_phone(phone)
        return user is not None
    
    async def is_email_taken(self, email: str) -> bool:
        """Check if email is already registered."""
        user = await self.get_by_email(email)
        return user is not None
