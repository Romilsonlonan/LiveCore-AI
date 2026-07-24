"""
Task Domain Schemas
Pydantic schemas for the Tasks domain
"""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict

from .models import TaskStatus, TaskPriority


class TaskBase(BaseModel):
    """Base task schema"""
    title: str = Field(..., max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.MEDIUM
    area: str = Field(..., description="Area: frontend, backend, tests, devops, planejamento")
    agent_id: Optional[UUID] = Field(None, description="ID of the agent responsible")
    phase: Optional[str] = Field(None, description="Phase: setup, architecture, implementation, etc.")


class TaskCreate(TaskBase):
    """Schema for creating a new task"""
    pass


class TaskRead(TaskBase):
    """Schema for reading task data"""
    id: UUID
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class TaskUpdate(BaseModel):
    """Schema for updating task data"""
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    agent_id: Optional[UUID] = None
    phase: Optional[str] = None


class TaskListResponse(BaseModel):
    """Schema for listing tasks"""
    tasks: List[TaskRead]
    total: int
    page: int
    limit: int