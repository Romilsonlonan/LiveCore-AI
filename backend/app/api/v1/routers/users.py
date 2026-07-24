"""
Users Router
API endpoints for user management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated

from ....dependencies import DbSessionDep, AppSettingsDep
from ....config import Settings
from ....domains.users.schemas import (
    UserRead,
    UserCreate,
    UserUpdate,
    TokenResponse,
    TokenRefreshResponse,
)
from ....domains.users.services import UserService

# Create router
router = APIRouter(prefix="/users", tags=["users"])


# Dependency for UserService
async def get_user_service(
    db_session: DbSessionDep,
    settings: AppSettingsDep
) -> UserService:
    return UserService(db_session, settings)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


@router.post(
    "/",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    description="Register a new user in the system"
)
async def create_user(
    user_data: UserCreate,
    user_service: UserServiceDep
) -> UserRead:
    """Create a new user"""
    return await user_service.create(user_data)


@router.get(
    "/{user_id}",
    response_model=UserRead,
    summary="Get user by ID",
    description="Retrieve user information by ID"
)
async def get_user(
    user_id: str,
    user_service: UserServiceDep
) -> UserRead:
    """Get user by ID"""
    return await user_service.get_by_id(user_id)


@router.get(
    "/me",
    response_model=UserRead,
    summary="Get current user",
    description="Get information about the currently authenticated user"
)
async def get_current_user(
    user_service: UserServiceDep,
    current_user: dict = Depends(lambda: {"user_id": "current"})  # TODO: Replace with actual auth
) -> UserRead:
    """Get current user"""
    # TODO: Implement with actual authentication
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Authentication not yet implemented"
    )


@router.patch(
    "/{user_id}",
    response_model=UserRead,
    summary="Update user",
    description="Update user information"
)
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    user_service: UserServiceDep
) -> UserRead:
    """Update user"""
    return await user_service.update(user_id, user_data)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
    description="Delete a user from the system"
)
async def delete_user(
    user_id: str,
    user_service: UserServiceDep
) -> None:
    """Delete user"""
    await user_service.delete(user_id)
