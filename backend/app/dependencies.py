"""
Dependency Injection Container
Manages application dependencies using FastAPI's Depends
"""

from typing import Annotated, AsyncGenerator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from .config import get_settings, Settings
from .infrastructure.database.session import async_session_maker
from .domains.users.services import UserService
from .domains.agents.services import AgentService
from .domains.tasks.services import TaskService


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


# Service dependencies
async def get_user_service(db_session: DbSessionDep) -> UserService:
    """Get UserService instance"""
    from .config import get_settings
    return UserService(db_session, get_settings())


async def get_agent_service(db_session: DbSessionDep) -> AgentService:
    """Get AgentService instance"""
    return AgentService(db_session)


async def get_task_service(db_session: DbSessionDep) -> TaskService:
    """Get TaskService instance"""
    return TaskService(db_session)


# Type aliases for dependencies
AppSettingsDep = Annotated[Settings, Depends(get_app_settings)]
DbSessionDep = Annotated[AsyncSession, Depends(get_db_session)]
UserServiceDep = Annotated[UserService, Depends(get_user_service)]
AgentServiceDep = Annotated[AgentService, Depends(get_agent_service)]
TaskServiceDep = Annotated[TaskService, Depends(get_task_service)]
