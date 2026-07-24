"""
Tasks Router
API endpoints for task management (Spec-Kit integration)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from uuid import UUID, uuid4
from enum import Enum

from ....dependencies import DbSessionDep

# Create router
router = APIRouter(prefix="/tasks", tags=["tasks"])


# Enums
class TaskStatus(str, Enum):
    pending = "pending"
    in_progress = "in_progress"
    completed = "completed"
    cancelled = "cancelled"
    failed = "failed"


class TaskPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


# Schemas
class TaskBase(BaseModel):
    """Base task schema"""
    title: str = Field(..., max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: TaskStatus = TaskStatus.pending
    priority: TaskPriority = TaskPriority.medium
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
    
    class Config:
        from_attributes = True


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


# In-memory storage (temporary, replace with database)
_tasks_db = {}


@router.post(
    "/",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Create a new task for the Spec-Kit workflow"
)
async def create_task(task_data: TaskCreate) -> TaskRead:
    """Create a new task"""
    task_id = uuid4()
    now = datetime.utcnow()
    
    task = TaskRead(
        id=task_id,
        **task_data.model_dump(),
        created_at=now,
        updated_at=now
    )
    
    _tasks_db[task_id] = task
    return task


@router.get(
    "/",
    response_model=TaskListResponse,
    summary="List all tasks",
    description="Retrieve a paginated list of all tasks"
)
async def list_tasks(
    page: int = 1,
    limit: int = 10,
    area: Optional[str] = None,
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None
) -> TaskListResponse:
    """List all tasks with optional filters"""
    tasks = list(_tasks_db.values())
    
    # Apply filters
    if area:
        tasks = [t for t in tasks if t.area == area]
    if status:
        tasks = [t for t in tasks if t.status == status]
    if priority:
        tasks = [t for t in tasks if t.priority == priority]
    
    total = len(tasks)
    
    # Simple pagination
    start = (page - 1) * limit
    end = start + limit
    paginated_tasks = tasks[start:end]
    
    return TaskListResponse(
        tasks=paginated_tasks,
        total=total,
        page=page,
        limit=limit
    )


@router.get(
    "/{task_id}",
    response_model=TaskRead,
    summary="Get task by ID",
    description="Retrieve task information by ID"
)
async def get_task(task_id: UUID) -> TaskRead:
    """Get task by ID"""
    if task_id not in _tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {task_id} not found"
        )
    return _tasks_db[task_id]


@router.patch(
    "/{task_id}",
    response_model=TaskRead,
    summary="Update task",
    description="Update task information"
)
async def update_task(
    task_id: UUID,
    task_data: TaskUpdate
) -> TaskRead:
    """Update task"""
    if task_id not in _tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {task_id} not found"
        )
    
    task = _tasks_db[task_id]
    update_data = task_data.model_dump(exclude_unset=True)
    
    for key, value in update_data.items():
        setattr(task, key, value)
    
    # Update completed_at if status changed to completed
    if task_data.status == TaskStatus.completed and task.completed_at is None:
        task.completed_at = datetime.utcnow()
    
    task.updated_at = datetime.utcnow()
    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete task",
    description="Delete a task from the system"
)
async def delete_task(task_id: UUID) -> None:
    """Delete task"""
    if task_id not in _tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {task_id} not found"
        )
    del _tasks_db[task_id]


@router.post(
    "/{task_id}/start",
    response_model=TaskRead,
    summary="Start task",
    description="Mark a task as in progress"
)
async def start_task(task_id: UUID) -> TaskRead:
    """Start a task"""
    if task_id not in _tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {task_id} not found"
        )
    
    task = _tasks_db[task_id]
    task.status = TaskStatus.in_progress
    task.updated_at = datetime.utcnow()
    return task


@router.post(
    "/{task_id}/complete",
    response_model=TaskRead,
    summary="Complete task",
    description="Mark a task as completed"
)
async def complete_task(task_id: UUID) -> TaskRead:
    """Complete a task"""
    if task_id not in _tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {task_id} not found"
        )
    
    task = _tasks_db[task_id]
    task.status = TaskStatus.completed
    task.completed_at = datetime.utcnow()
    task.updated_at = datetime.utcnow()
    return task
