"""
Dependency Injection Container
Manages application dependencies using FastAPI's Depends
"""

from typing import Annotated, AsyncGenerator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from .config import get_settings, Settings
from .infrastructure.database.session import async_session_maker


# Settings dependency
async def get_app_settings() -> Settings:
    """Get application settings"""
    return get_settings()


# Database session dependency
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Get async database session"""
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# Type aliases for dependencies
AppSettingsDep = Annotated[Settings, Depends(get_app_settings)]
DbSessionDep = Annotated[AsyncSession, Depends(get_db_session)]
