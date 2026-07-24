"""
Database Base Model
SQLAlchemy declarative base and common configurations
"""

from typing import Any, Generic, TypeVar, Type
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import DateTime, func
from datetime import datetime


class BaseModel(DeclarativeBase):
    """Base model for all SQLAlchemy models"""
    
    # Common columns for all models
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    def to_dict(self) -> dict[str, Any]:
        """Convert model instance to dictionary"""
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


# Generic type for repository
T = TypeVar('T', bound=BaseModel)


class BaseRepository(Generic[T]):
    """Base repository with common CRUD operations"""
    
    def __init__(self, model_class: Type[T], db_session: Any):
        self.model_class = model_class
        self.db_session = db_session
    
    async def create(self, entity: T) -> T:
        """Create a new entity"""
        self.db_session.add(entity)
        await self.db_session.flush()
        await self.db_session.refresh(entity)
        return entity
    
    async def update(self, entity: T) -> T:
        """Update an existing entity"""
        self.db_session.add(entity)
        await self.db_session.flush()
        await self.db_session.refresh(entity)
        return entity
    
    async def delete(self, entity: T) -> None:
        """Delete an entity"""
        await self.db_session.delete(entity)
        await self.db_session.flush()
