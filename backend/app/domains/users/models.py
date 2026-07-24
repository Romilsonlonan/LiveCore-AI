"""
User Domain Models
SQLAlchemy models for the Users domain
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ...infrastructure.database.base import BaseModel

if TYPE_CHECKING:
    from .schemas import UserCreate


class User(BaseModel):
    """User entity representing a system user"""
    
    __tablename__ = "users"
    
    # Columns
    id: Mapped[str] = mapped_column(String(36), primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False)
    email_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relationships
    # Add relationships here as needed
    
    @classmethod
    def from_create_schema(cls, user_data: "UserCreate") -> "User":
        """Create a User instance from UserCreate schema"""
        from uuid import uuid4
        from ..core.security import get_password_hash
        
        return cls(
            id=str(uuid4()),
            email=user_data.email,
            hashed_password=get_password_hash(user_data.password),
            full_name=user_data.full_name,
            is_active=True,
            is_superuser=False,
            email_verified=False,
        )
    
    def verify_password(self, password: str) -> bool:
        """Verify if the provided password matches the stored hash"""
        from ..core.security import verify_password
        return verify_password(password, self.hashed_password)
