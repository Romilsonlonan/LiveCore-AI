"""
User Domain Schemas
Pydantic schemas for the Users domain
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class TokenData(BaseModel):
    """JWT token payload data"""
    
    user_id: str
    email: str
    is_superuser: bool = False
    
    model_config = ConfigDict(from_attributes=True)


class UserBase(BaseModel):
    """Base user schema"""
    
    email: EmailStr
    full_name: str
    is_active: bool = True
    is_superuser: bool = False


class UserCreate(UserBase):
    """Schema for creating a new user"""
    
    password: str = Field(..., min_length=8, max_length=128)


class UserRead(UserBase):
    """Schema for reading user data"""
    
    id: str
    email_verified: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    """Schema for updating user data"""
    
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    password: Optional[str] = Field(None, min_length=8, max_length=128)
    is_active: Optional[bool] = None
    is_superuser: Optional[bool] = None
    email_verified: Optional[bool] = None


class TokenResponse(BaseModel):
    """Schema for authentication token response"""
    
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenRefreshResponse(BaseModel):
    """Schema for token refresh response"""
    
    access_token: str
    token_type: str = "bearer"
    expires_in: int
