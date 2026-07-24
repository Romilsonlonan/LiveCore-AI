"""
Auth Router
API endpoints for authentication
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated

from ....dependencies import DbSessionDep, AppSettingsDep
from ....config import Settings
from ....domains.users.schemas import (
    TokenResponse,
    TokenRefreshResponse,
)
from ....domains.users.services import UserService

# Create router
router = APIRouter(prefix="/auth", tags=["authentication"])


# Dependency for UserService
async def get_user_service(
    db_session: DbSessionDep,
    settings: AppSettingsDep
) -> UserService:
    return UserService(db_session, settings)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


@router.post(
    "/token",
    response_model=TokenResponse,
    summary="Get access token",
    description="Authenticate and get JWT access and refresh tokens"
)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    user_service: UserServiceDep
) -> TokenResponse:
    """Authenticate user and return tokens"""
    user, _ = await user_service.authenticate(
        form_data.username,
        form_data.password
    )
    return await user_service.create_tokens(user)


@router.post(
    "/refresh",
    response_model=TokenRefreshResponse,
    summary="Refresh access token",
    description="Get a new access token using a refresh token"
)
async def refresh_token(
    refresh_token: str,
    user_service: UserServiceDep
) -> TokenRefreshResponse:
    """Refresh access token"""
    return await user_service.refresh_token(refresh_token)


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Logout",
    description="Invalidate current session"
)
async def logout() -> None:
    """Logout - Invalidate current session"""
    # TODO: Implement token blacklisting or short-lived tokens
    # For now, with JWT, logout is client-side (remove token from client)
    pass
