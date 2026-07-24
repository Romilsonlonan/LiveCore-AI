"""
Tasks Router
API endpoints for task management (Spec-Kit integration)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from uuid import UUID

from ....dependencies import TaskServiceDep
from ....domains.tasks.schemas import (
    TaskCreate,
    TaskRead,
    TaskUpdate,
    TaskListResponse,
)
from ....domains.tasks.models import TaskStatus, TaskPriority

# Create router
router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post(
    "/",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Create a new task for the Spec-Kit workflow"
)
async def create_task(
    task_data: TaskCreate,
    task_service: TaskServiceDep
) -> TaskRead:
    """Create a new task"""
    return await task_service.create(task_data)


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
    status: Optional[str] = None,
    priority: Optional[str] = None,
    agent_id: Optional[str] = None,
    phase: Optional[str] = None,
    task_service: TaskServiceDep = Depends(TaskServiceDep)
) -> TaskListResponse:
    """List all tasks with optional filters"""
    return await task_service.list_all(
        page=page,
        limit=limit,
        area=area,
        status=status,
        priority=priority,
        agent_id=agent_id,
        phase=phase
    )


@router.get(
    "/{task_id}",
    response_model=TaskRead,
    summary="Get task by ID",
    description="Retrieve task information by ID"
)
async def get_task(
    task_id: UUID,
    task_service: TaskServiceDep
) -> TaskRead:
    """Get task by ID"""
    return await task_service.get_by_id(str(task_id))


@router.patch(
    "/{task_id}",
    response_model=TaskRead,
    summary="Update task",
    description="Update task information"
)
async def update_task(
    task_id: UUID,
    task_data: TaskUpdate,
    task_service: TaskServiceDep
) -> TaskRead:
    """Update task"""
    return await task_service.update(str(task_id), task_data)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete task",
    description="Delete a task from the system"
)
async def delete_task(
    task_id: UUID,
    task_service: TaskServiceDep
) -> None:
    """Delete task"""
    await task_service.delete(str(task_id))


@router.post(
    "/{task_id}/start",
    response_model=TaskRead,
    summary="Start task",
    description="Mark a task as in progress"
)
async def start_task(
    task_id: UUID,
    task_service: TaskServiceDep
) -> TaskRead:
    """Start a task"""
    return await task_service.start(str(task_id))


@router.post(
    "/{task_id}/complete",
    response_model=TaskRead,
    summary="Complete task",
    description="Mark a task as completed"
)
async def complete_task(
    task_id: UUID,
    task_service: TaskServiceDep
) -> TaskRead:
    """Complete a task"""
    return await task_service.complete(str(task_id))


@router.post(
    "/{task_id}/cancel",
    response_model=TaskRead,
    summary="Cancel task",
    description="Cancel a task"
)
async def cancel_task(
    task_id: UUID,
    task_service: TaskServiceDep
) -> TaskRead:
    """Cancel a task"""
    return await task_service.cancel(str(task_id))


@router.post(
    "/{task_id}/fail",
    response_model=TaskRead,
    summary="Fail task",
    description="Mark a task as failed"
)
async def fail_task(
    task_id: UUID,
    reason: Optional[str] = None,
    task_service: TaskServiceDep = Depends(TaskServiceDep)
) -> TaskRead:
    """Mark a task as failed"""
    return await task_service.fail(str(task_id), reason)
