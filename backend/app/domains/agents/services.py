"""
Agent Domain Services
Business logic for agent operations
"""

from typing import Optional, List
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...dependencies import DbSessionDep
from .models import Agent, AgentType, AgentStatus
from .schemas import AgentCreate, AgentRead, AgentUpdate, AgentListResponse
from .repositories import AgentRepository
from ...core.exceptions import NotFoundException, ConflictException


class AgentService:
    """Service layer for agent operations"""
    
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
        self.repository = AgentRepository(db_session)
    
    async def create(self, agent_data: AgentCreate) -> AgentRead:
        """Create a new agent"""
        # Check if agent with same name already exists
        existing_agent = await self.repository.get_by_name(agent_data.name)
        if existing_agent:
            raise ConflictException(f"Agent with name '{agent_data.name}' already exists")
        
        # Create agent
        agent = Agent.from_create_schema(agent_data)
        created_agent = await self.repository.create(agent)
        
        return AgentRead.model_validate(created_agent)
    
    async def get_by_id(self, agent_id: str) -> AgentRead:
        """Get an agent by ID"""
        agent = await self.repository.get_by_id(agent_id)
        if not agent:
            raise NotFoundException("Agent", agent_id)
        return AgentRead.model_validate(agent)
    
    async def get_by_name(self, name: str) -> AgentRead:
        """Get an agent by name"""
        agent = await self.repository.get_by_name(name)
        if not agent:
            raise NotFoundException("Agent", name)
        return AgentRead.model_validate(agent)
    
    async def list_all(
        self,
        page: int = 1,
        limit: int = 10,
        agent_type: Optional[AgentType] = None,
        area: Optional[str] = None,
        status: Optional[AgentStatus] = None
    ) -> AgentListResponse:
        """List all agents with optional filters"""
        query_agents = []
        
        # Get agents based on filters
        if agent_type:
            query_agents = await self.repository.get_by_type(agent_type)
        elif area:
            query_agents = await self.repository.get_by_area(area)
        elif status:
            query_agents = await self.repository.get_by_status(status)
        else:
            # Get all agents
            stmt = select(Agent)
            result = await self.db_session.execute(stmt)
            query_agents = result.scalars().all()
        
        total = len(query_agents)
        
        # Simple pagination
        start = (page - 1) * limit
        end = start + limit
        paginated_agents = query_agents[start:end]
        
        return AgentListResponse(
            agents=[AgentRead.model_validate(agent) for agent in paginated_agents],
            total=total,
            page=page,
            limit=limit
        )
    
    async def update(self, agent_id: str, agent_data: AgentUpdate) -> AgentRead:
        """Update an agent"""
        agent = await self.repository.get_by_id(agent_id)
        if not agent:
            raise NotFoundException("Agent", agent_id)
        
        # Update fields
        if agent_data.name:
            # Check if new name already exists
            existing_agent = await self.repository.get_by_name(agent_data.name)
            if existing_agent and existing_agent.id != agent_id:
                raise ConflictException(f"Agent with name '{agent_data.name}' already exists")
            agent.name = agent_data.name
        
        if agent_data.description is not None:
            agent.description = agent_data.description
        if agent_data.agent_type:
            agent.agent_type = agent_data.agent_type
        if agent_data.area is not None:
            agent.area = agent_data.area
        if agent_data.version:
            agent.version = agent_data.version
        if agent_data.status:
            agent.status = agent_data.status
        
        updated_agent = await self.repository.update(agent)
        return AgentRead.model_validate(updated_agent)
    
    async def delete(self, agent_id: str) -> None:
        """Delete an agent"""
        agent = await self.repository.get_by_id(agent_id)
        if not agent:
            raise NotFoundException("Agent", agent_id)
        await self.repository.delete(agent)
    
    async def activate(self, agent_id: str) -> AgentRead:
        """Activate an agent"""
        agent = await self.repository.get_by_id(agent_id)
        if not agent:
            raise NotFoundException("Agent", agent_id)
        
        agent.status = AgentStatus.ACTIVE
        updated_agent = await self.repository.update(agent)
        return AgentRead.model_validate(updated_agent)
    
    async def deactivate(self, agent_id: str) -> AgentRead:
        """Deactivate an agent"""
        agent = await self.repository.get_by_id(agent_id)
        if not agent:
            raise NotFoundException("Agent", agent_id)
        
        agent.status = AgentStatus.INACTIVE
        updated_agent = await self.repository.update(agent)
        return AgentRead.model_validate(updated_agent)
