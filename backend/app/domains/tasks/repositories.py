"""
Task Domain Repositories
Data access layer for the Tasks domain
"""

from typing import Optional, List
from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Task, TaskStatus, TaskPriority
from ...infrastructure.database.base import BaseRepository


class TaskRepository(BaseRepository[Task]):
    """Repository for Task operations"""
    
    def __init__(self, db_session: AsyncSession):
        super().__init__(Task, db_session)
    
    async def get_by_area(self, area: str) -> List[Task]:
        """Get all tasks by area"""
        stmt = select(Task).where(Task.area == area)
        result = await self.db_session.execute(stmt)
        return result.scalars().all()
    
    async def get_by_status(self, status: TaskStatus) -> List[Task]:
        """Get all tasks by status"""
        stmt = select(Task).where(Task.status == status)
        result = await self.db_session.execute(stmt)
        return result.scalars().all()
    
    async def get_by_priority(self, priority: TaskPriority) -> List[Task]:
        """Get all tasks by priority"""
        stmt = select(Task).where(Task.priority == priority)
        result = await self.db_session.execute(stmt)
        return result.scalars().all()
    
    async def get_by_agent(self, agent_id: str) -> List[Task]:
        """Get all tasks by agent ID"""
        stmt = select(Task).where(Task.agent_id == agent_id)
        result = await self.db_session.execute(stmt)
        return result.scalars().all()
    
    async def get_by_phase(self, phase: str) -> List[Task]:
        """Get all tasks by phase"""
        stmt = select(Task).where(Task.phase == phase)
        result = await self.db_session.execute(stmt)
        return result.scalars().all()
    
    async def get_pending_tasks(self) -> List[Task]:
        """Get all pending tasks"""
        stmt = select(Task).where(Task.status == TaskStatus.PENDING)
        result = await self.db_session.execute(stmt)
        return result.scalars().all()
    
    async def get_in_progress_tasks(self) -> List[Task]:
        """Get all in-progress tasks"""
        stmt = select(Task).where(Task.status == TaskStatus.IN_PROGRESS)
        result = await self.db_session.execute(stmt)
        return result.scalars().all()
