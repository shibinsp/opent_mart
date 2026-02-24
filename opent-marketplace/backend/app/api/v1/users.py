"""
User management endpoints.
"""
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    get_db_session,
    get_current_user,
    get_current_admin_user,
)
from app.models.user import User
from app.schemas.user import UserUpdate, UserUpdateMe, UserResponse, PasswordChange
from app.schemas.common import MessageResponse
from app.services.user import UserService

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_user),
):
    """Get current user profile."""
    return current_user


@router.patch("/me", response_model=UserResponse)
async def update_me(
    user_data: UserUpdateMe,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update current user profile.
    
    - **email**: Email address (optional)
    - **full_name**: Full name (optional)
    - **avatar_url**: Avatar URL (optional)
    """
    user_service = UserService(db)
    
    # Check email uniqueness if provided
    if user_data.email and user_data.email != current_user.email:
        if await user_service.is_email_taken(user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )
    
    updated_user = await user_service.update(current_user, UserUpdate(**user_data.model_dump()))
    return updated_user


@router.post("/me/password", response_model=MessageResponse)
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Change current user password.
    
    - **current_password**: Current password (required)
    - **new_password**: New password (required, min 8 characters)
    """
    from app.core.security import verify_password
    
    # Verify current password
    if not current_user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No password set for this account",
        )
    
    if not verify_password(password_data.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )
    
    # Update password
    user_service = UserService(db)
    await user_service.change_password(current_user, password_data.new_password)
    
    return {"message": "Password changed successfully"}


@router.delete("/me", response_model=MessageResponse)
async def delete_me(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Delete (deactivate) current user account."""
    user_service = UserService(db)
    await user_service.delete(current_user)
    
    return {"message": "Account deactivated successfully"}


# Admin-only endpoints

@router.get("/", response_model=List[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    List all users (admin only).
    
    - **skip**: Number of users to skip (pagination)
    - **limit**: Maximum number of users to return
    """
    from sqlalchemy import select
    
    result = await db.execute(select(User).offset(skip).limit(limit))
    users = result.scalars().all()
    
    return users


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Get a specific user by ID (admin only)."""
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    return user


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update a specific user (admin only).
    
    - **email**: Email address (optional)
    - **full_name**: Full name (optional)
    - **avatar_url**: Avatar URL (optional)
    - **is_active**: Active status (optional)
    """
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    # Check email uniqueness if provided
    if user_data.email and user_data.email != user.email:
        if await user_service.is_email_taken(user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )
    
    updated_user = await user_service.update(user, user_data)
    return updated_user


@router.delete("/{user_id}", response_model=MessageResponse)
async def delete_user(
    user_id: UUID,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db_session),
):
    """Delete (deactivate) a specific user (admin only)."""
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    await user_service.delete(user)
    
    return {"message": "User deactivated successfully"}
