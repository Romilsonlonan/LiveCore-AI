"""
Agent Domain Models
SQLAlchemy models for the Agents domain
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional
from enum import Enum

from sqlalchemy import String, Enum as SQLEnum, DateTime, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ...infrastructure.database.base import BaseModel

if TYPE_CHECKING:
    from .schemas import AgentCreate


class AgentType(str, Enum):
    """Types of agents in the system"""
    MANAGER = "manager"
    SUBMANAGER = "submanager"
    SPECIALIST = "specialist"


class AgentStatus(str, Enum):
    """Status of an agent"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"


class Agent(BaseModel):
    """Agent entity representing an AI agent"""
    
    __tablename__ = "agents"
    
    # Columns
    id: Mapped[str] = mapped_column(String(36), primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    agent_type: Mapped[AgentType] = mapped_column(
        SQLEnum(AgentType), nullable=False, index=True
    )
    area: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    version: Mapped[str] = mapped_column(String(20), default="1.0.0")
    status: Mapped[AgentStatus] = mapped_column(
        SQLEnum(AgentStatus), default=AgentStatus.ACTIVE, index=True
    )
    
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
    tasks: Mapped[list["Task"]] = relationship(
        "Task",
        back_populates="agent",
        foreign_keys="Task.agent_id"
    )
    
    @classmethod
    def from_create_schema(cls, agent_data: "AgentCreate") -> "Agent":
        """Create an Agent instance from AgentCreate schema"""
        from uuid import uuid4
        
        return cls(
            id=str(uuid4()),
            name=agent_data.name,
            description=agent_data.description,
            agent_type=agent_data.agent_type,
            area=agent_data.area,
            version=agent_data.version or "1.0.0",
            status=AgentStatus.ACTIVE,
        )
