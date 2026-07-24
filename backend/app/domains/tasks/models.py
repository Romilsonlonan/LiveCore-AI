"""
Task Domain Models
SQLAlchemy models for the Tasks domain
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional
from enum import Enum

from sqlalchemy import String, Enum as SQLEnum, DateTime, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ...infrastructure.database.base import BaseModel

if TYPE_CHECKING:
    from .schemas import TaskCreate


class TaskStatus(str, Enum):
    """Status of a task"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"


class TaskPriority(str, Enum):
    """Priority of a task"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Task(BaseModel):
    """Task entity representing a workflow task"""
    
    __tablename__ = "tasks"
    
    # Columns
    id: Mapped[str] = mapped_column(String(36), primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True)
    status: Mapped[TaskStatus] = mapped_column(
        SQLEnum(TaskStatus), default=TaskStatus.PENDING, index=True
    )
    priority: Mapped[TaskPriority] = mapped_column(
        SQLEnum(TaskPriority), default=TaskPriority.MEDIUM, index=True
    )
    area: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    agent_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("agents.id"), nullable=True, index=True
    )
    phase: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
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
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    
    # Relationships
    agent: Mapped[Optional["Agent"]] = relationship(
        "Agent",
        back_populates="tasks",
        foreign_keys=[agent_id]
    )
    
    @classmethod
    def from_create_schema(cls, task_data: "TaskCreate") -> "Task":
        """Create a Task instance from TaskCreate schema"""
        from uuid import uuid4
        
        return cls(
            id=str(uuid4()),
            title=task_data.title,
            description=task_data.description,
            status=task_data.status or TaskStatus.PENDING,
            priority=task_data.priority or TaskPriority.MEDIUM,
            area=task_data.area,
            agent_id=task_data.agent_id,
            phase=task_data.phase,
        )
