"""
User Domain Services
Business logic for user operations
"""

from typing import Optional, Tuple
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...dependencies import DbSessionDep, AppSettingsDep
from ...config import Settings
from .models import User
from .schemas import UserCreate, UserRead, UserUpdate, TokenData, TokenResponse, TokenRefreshResponse
from .repositories import UserRepository
from ..core.security import (
    create_access_token,
    create_refresh_token,
    get_password_hash,
    verify_password,
)
from ..core.exceptions import (
    NotFoundException,
    ConflictException,
    AuthenticationException,
)


class UserService:
    """Service layer for user operations"""
    
    def __init__(
        self,
        db_session: AsyncSession,
        settings: Settings
    ):
        self.db_session = db_session
        self.settings = settings
        self.repository = UserRepository(db_session)
    
    async def create(self, user_data: UserCreate) -> UserRead:
        """Create a new user"""
        # Check if email already exists
        existing_user = await self.repository.get_by_email(user_data.email)
        if existing_user:
            raise ConflictException(f"Usuário com email {user_data.email} já existe")
        
        # Create user
        user = User.from_create_schema(user_data)
        created_user = await self.repository.create(user)
        
        return UserRead.model_validate(created_user)
    
    async def get_by_id(self, user_id: str) -> UserRead:
        """Get a user by ID"""
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundException("User", user_id)
        return UserRead.model_validate(user)
    
    async def get_by_email(self, email: str) -> UserRead:
        """Get a user by email"""
        user = await self.repository.get_by_email(email)
        if not user:
            raise NotFoundException("User", email)
        return UserRead.model_validate(user)
    
    async def update(self, user_id: str, user_data: UserUpdate) -> UserRead:
        """Update a user"""
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundException("User", user_id)
        
        # Update fields
        if user_data.email:
            user.email = user_data.email
        if user_data.full_name:
            user.full_name = user_data.full_name
        if user_data.password:
            user.hashed_password = get_password_hash(user_data.password)
        if user_data.is_active is not None:
            user.is_active = user_data.is_active
        if user_data.is_superuser is not None:
            user.is_superuser = user_data.is_superuser
        if user_data.email_verified is not None:
            user.email_verified = user_data.email_verified
        
        updated_user = await self.repository.update(user)
        return UserRead.model_validate(updated_user)
    
    async def delete(self, user_id: str) -> None:
        """Delete a user"""
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundException("User", user_id)
        await self.repository.delete(user)
    
    async def authenticate(self, email: str, password: str) -> Tuple[User, str]:
        """Authenticate a user and return access token"""
        user = await self.repository.get_by_email(email)
        if not user or not user.is_active:
            raise AuthenticationException("Email ou senha inválidos")
        
        if not user.verify_password(password):
            raise AuthenticationException("Email ou senha inválidos")
        
        return user, create_access_token(
            {
                "user_id": user.id,
                "email": user.email,
                "is_superuser": user.is_superuser
            },
            self.settings
        )
    
    async def create_tokens(self, user: User) -> TokenResponse:
        """Create access and refresh tokens for a user"""
        access_token = create_access_token(
            {
                "user_id": user.id,
                "email": user.email,
                "is_superuser": user.is_superuser
            },
            self.settings
        )
        
        refresh_token = create_refresh_token(
            {
                "user_id": user.id,
                "email": user.email
            },
            self.settings
        )
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=self.settings.jwt_access_token_expire_minutes * 60
        )
    
    async def refresh_token(self, refresh_token: str) -> TokenRefreshResponse:
        """Refresh access token using refresh token"""
        from ..core.security import decode_token
        
        try:
            token_data = decode_token(refresh_token, self.settings)
            if token_data.type != "refresh":
                raise AuthenticationException("Token inválido")
            
            user = await self.repository.get_by_id(token_data.user_id)
            if not user or not user.is_active:
                raise AuthenticationException("Usuário não encontrado ou inativo")
            
            new_access_token = create_access_token(
                {
                    "user_id": user.id,
                    "email": user.email,
                    "is_superuser": user.is_superuser
                },
                self.settings
            )
            
            return TokenRefreshResponse(
                access_token=new_access_token,
                expires_in=self.settings.jwt_access_token_expire_minutes * 60
            )
        except Exception as e:
            raise AuthenticationException(str(e))
