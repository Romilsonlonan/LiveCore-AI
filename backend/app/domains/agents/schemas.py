"""
Agent Domain Schemas
Pydantic schemas for the Agents domain
"""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict

from .models import AgentType, AgentStatus


class AgentBase(BaseModel):
    """Base agent schema"""
    name: str = Field(..., max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    agent_type: AgentType
    area: Optional[str] = Field(None, max_length=50)
    version: str = "1.0.0"


class AgentCreate(AgentBase):
    """Schema for creating a new agent"""
    pass


class AgentRead(AgentBase):
    """Schema for reading agent data"""
    id: UUID
    status: AgentStatus
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class AgentUpdate(BaseModel):
    """Schema for updating agent data"""
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    agent_type: Optional[AgentType] = None
    area: Optional[str] = Field(None, max_length=50)
    version: Optional[str] = None
    status: Optional[AgentStatus] = None


class AgentListResponse(BaseModel):
    """Schema for listing agents"""
    agents: List[AgentRead]
    total: int
    page: int
    limit: int