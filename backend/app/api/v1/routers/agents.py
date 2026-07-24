"""
Agents Router
API endpoints for AI agent management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from uuid import UUID, uuid4

from ....dependencies import DbSessionDep

# Create router
router = APIRouter(prefix="/agents", tags=["agents"])


# Schemas
class AgentBase(BaseModel):
    """Base agent schema"""
    name: str = Field(..., max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    agent_type: str = Field(..., description="Type of agent: manager, submanager, specialist")
    area: Optional[str] = Field(None, description="Area: backend, frontend, planejamento, etc.")
    version: str = "1.0.0"


class AgentCreate(AgentBase):
    """Schema for creating a new agent"""
    pass


class AgentRead(AgentBase):
    """Schema for reading agent data"""
    id: UUID
    status: str = "active"
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class AgentUpdate(BaseModel):
    """Schema for updating agent data"""
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    status: Optional[str] = None
    version: Optional[str] = None


class AgentListResponse(BaseModel):
    """Schema for listing agents"""
    agents: List[AgentRead]
    total: int
    page: int
    limit: int


# In-memory storage (temporary, replace with database)
_agents_db = {}


@router.post(
    "/",
    response_model=AgentRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new agent",
    description="Register a new AI agent in the system"
)
async def create_agent(agent_data: AgentCreate) -> AgentRead:
    """Create a new agent"""
    agent_id = uuid4()
    now = datetime.utcnow()
    
    agent = AgentRead(
        id=agent_id,
        **agent_data.model_dump(),
        status="active",
        created_at=now,
        updated_at=now
    )
    
    _agents_db[agent_id] = agent
    return agent


@router.get(
    "/",
    response_model=AgentListResponse,
    summary="List all agents",
    description="Retrieve a paginated list of all registered agents"
)
async def list_agents(
    page: int = 1,
    limit: int = 10
) -> AgentListResponse:
    """List all agents with pagination"""
    agents = list(_agents_db.values())
    total = len(agents)
    
    # Simple pagination
    start = (page - 1) * limit
    end = start + limit
    paginated_agents = agents[start:end]
    
    return AgentListResponse(
        agents=paginated_agents,
        total=total,
        page=page,
        limit=limit
    )


@router.get(
    "/{agent_id}",
    response_model=AgentRead,
    summary="Get agent by ID",
    description="Retrieve agent information by ID"
)
async def get_agent(agent_id: UUID) -> AgentRead:
    """Get agent by ID"""
    if agent_id not in _agents_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent with ID {agent_id} not found"
        )
    return _agents_db[agent_id]


@router.patch(
    "/{agent_id}",
    response_model=AgentRead,
    summary="Update agent",
    description="Update agent information"
)
async def update_agent(
    agent_id: UUID,
    agent_data: AgentUpdate
) -> AgentRead:
    """Update agent"""
    if agent_id not in _agents_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent with ID {agent_id} not found"
        )
    
    agent = _agents_db[agent_id]
    update_data = agent_data.model_dump(exclude_unset=True)
    
    for key, value in update_data.items():
        setattr(agent, key, value)
    
    agent.updated_at = datetime.utcnow()
    return agent


@router.delete(
    "/{agent_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete agent",
    description="Delete an agent from the system"
)
async def delete_agent(agent_id: UUID) -> None:
    """Delete agent"""
    if agent_id not in _agents_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent with ID {agent_id} not found"
        )
    del _agents_db[agent_id]


@router.post(
    "/{agent_id}/activate",
    response_model=AgentRead,
    summary="Activate agent",
    description="Activate an agent"
)
async def activate_agent(agent_id: UUID) -> AgentRead:
    """Activate agent"""
    if agent_id not in _agents_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent with ID {agent_id} not found"
        )
    
    agent = _agents_db[agent_id]
    agent.status = "active"
    agent.updated_at = datetime.utcnow()
    return agent


@router.post(
    "/{agent_id}/deactivate",
    response_model=AgentRead,
    summary="Deactivate agent",
    description="Deactivate an agent"
)
async def deactivate_agent(agent_id: UUID) -> AgentRead:
    """Deactivate agent"""
    if agent_id not in _agents_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent with ID {agent_id} not found"
        )
    
    agent = _agents_db[agent_id]
    agent.status = "inactive"
    agent.updated_at = datetime.utcnow()
    return agent
