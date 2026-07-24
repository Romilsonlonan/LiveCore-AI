"""
Agent Domain Repositories
Data access layer for the Agents domain
"""

from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Agent, AgentType, AgentStatus
from ...infrastructure.database.base import BaseRepository


class AgentRepository(BaseRepository[Agent]):
    """Repository for Agent operations"""
    
    def __init__(self, db_session: AsyncSession):
        super().__init__(Agent, db_session)
    
    async def get_by_name(self, name: str) -> Optional[Agent]:
        """Get agent by name"""
        stmt = select(Agent).where(Agent.name == name)
        result = await self.db_session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_by_type(self, agent_type: AgentType) -> List[Agent]:
        """Get all agents by type"""
        stmt = select(Agent).where(Agent.agent_type == agent_type)
        result = await self.db_session.execute(stmt)
        return result.scalars().all()
    
    async def get_by_area(self, area: str) -> List[Agent]:
        """Get all agents by area"""
        stmt = select(Agent).where(Agent.area == area)
        result = await self.db_session.execute(stmt)
        return result.scalars().all()
    
    async def get_by_status(self, status: AgentStatus) -> List[Agent]:
        """Get all agents by status"""
        stmt = select(Agent).where(Agent.status == status)
        result = await self.db_session.execute(stmt)
        return result.scalars().all()
