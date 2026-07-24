"""
Agents Router
API endpoints for AI agent management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from uuid import UUID

from ....dependencies import AgentServiceDep
from ....domains.agents.schemas import (
    AgentCreate,
    AgentRead,
    AgentUpdate,
    AgentListResponse,
)
from ....domains.agents.models import AgentStatus

# Create router
router = APIRouter(prefix="/agents", tags=["agents"])


@router.post(
    "/",
    response_model=AgentRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new agent",
    description="Register a new AI agent in the system"
)
async def create_agent(
    agent_data: AgentCreate,
    agent_service: AgentServiceDep
) -> AgentRead:
    """Create a new agent"""
    return await agent_service.create(agent_data)


@router.get(
    "/",
    response_model=AgentListResponse,
    summary="List all agents",
    description="Retrieve a paginated list of all registered agents"
)
async def list_agents(
    page: int = 1,
    limit: int = 10,
    agent_type: Optional[str] = None,
    area: Optional[str] = None,
    status: Optional[str] = None,
    agent_service: AgentServiceDep = Depends(AgentServiceDep)
) -> AgentListResponse:
    """List all agents with optional filters"""
    return await agent_service.list_all(
        page=page,
        limit=limit,
        agent_type=agent_type,
        area=area,
        status=status
    )


@router.get(
    "/{agent_id}",
    response_model=AgentRead,
    summary="Get agent by ID",
    description="Retrieve agent information by ID"
)
async def get_agent(
    agent_id: UUID,
    agent_service: AgentServiceDep
) -> AgentRead:
    """Get agent by ID"""
    return await agent_service.get_by_id(str(agent_id))


@router.patch(
    "/{agent_id}",
    response_model=AgentRead,
    summary="Update agent",
    description="Update agent information"
)
async def update_agent(
    agent_id: UUID,
    agent_data: AgentUpdate,
    agent_service: AgentServiceDep
) -> AgentRead:
    """Update agent"""
    return await agent_service.update(str(agent_id), agent_data)


@router.delete(
    "/{agent_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete agent",
    description="Delete an agent from the system"
)
async def delete_agent(
    agent_id: UUID,
    agent_service: AgentServiceDep
) -> None:
    """Delete agent"""
    await agent_service.delete(str(agent_id))


@router.post(
    "/{agent_id}/activate",
    response_model=AgentRead,
    summary="Activate agent",
    description="Activate an agent"
)
async def activate_agent(
    agent_id: UUID,
    agent_service: AgentServiceDep
) -> AgentRead:
    """Activate agent"""
    return await agent_service.activate(str(agent_id))


@router.post(
    "/{agent_id}/deactivate",
    response_model=AgentRead,
    summary="Deactivate agent",
    description="Deactivate an agent"
)
async def deactivate_agent(
    agent_id: UUID,
    agent_service: AgentServiceDep
) -> AgentRead:
    """Deactivate agent"""
    return await agent_service.deactivate(str(agent_id))
