"""
Task Domain Services
Business logic for task operations
"""

from typing import Optional, List
from datetime import datetime
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...dependencies import DbSessionDep
from .models import Task, TaskStatus, TaskPriority
from .schemas import TaskCreate, TaskRead, TaskUpdate, TaskListResponse
from .repositories import TaskRepository
from ...core.exceptions import NotFoundException


class TaskService:
    """Service layer for task operations"""
    
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
        self.repository = TaskRepository(db_session)
    
    async def create(self, task_data: TaskCreate) -> TaskRead:
        """Create a new task"""
        task = Task.from_create_schema(task_data)
        created_task = await self.repository.create(task)
        
        return TaskRead.model_validate(created_task)
    
    async def get_by_id(self, task_id: str) -> TaskRead:
        """Get a task by ID"""
        task = await self.repository.get_by_id(task_id)
        if not task:
            raise NotFoundException("Task", task_id)
        return TaskRead.model_validate(task)
    
    async def list_all(
        self,
        page: int = 1,
        limit: int = 10,
        area: Optional[str] = None,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        agent_id: Optional[str] = None,
        phase: Optional[str] = None
    ) -> TaskListResponse:
        """List all tasks with optional filters"""
        query_tasks: List[Task] = []
        
        # Apply filters
        if area:
            query_tasks = await self.repository.get_by_area(area)
        elif status:
            query_tasks = await self.repository.get_by_status(status)
        elif priority:
            query_tasks = await self.repository.get_by_priority(priority)
        elif agent_id:
            query_tasks = await self.repository.get_by_agent(agent_id)
        elif phase:
            query_tasks = await self.repository.get_by_phase(phase)
        else:
            # Get all tasks
            from sqlalchemy import select
            stmt = select(Task)
            result = await self.db_session.execute(stmt)
            query_tasks = result.scalars().all()
        
        total = len(query_tasks)
        
        # Simple pagination
        start = (page - 1) * limit
        end = start + limit
        paginated_tasks = query_tasks[start:end]
        
        return TaskListResponse(
            tasks=[TaskRead.model_validate(task) for task in paginated_tasks],
            total=total,
            page=page,
            limit=limit
        )
    
    async def update(self, task_id: str, task_data: TaskUpdate) -> TaskRead:
        """Update a task"""
        task = await self.repository.get_by_id(task_id)
        if not task:
            raise NotFoundException("Task", task_id)
        
        # Update fields
        if task_data.title:
            task.title = task_data.title
        if task_data.description is not None:
            task.description = task_data.description
        if task_data.status:
            task.status = task_data.status
            # Set completed_at if status changed to completed
            if task_data.status == TaskStatus.COMPLETED and task.completed_at is None:
                task.completed_at = datetime.utcnow()
        if task_data.priority:
            task.priority = task_data.priority
        if task_data.agent_id is not None:
            task.agent_id = task_data.agent_id
        if task_data.phase is not None:
            task.phase = task_data.phase
        
        updated_task = await self.repository.update(task)
        return TaskRead.model_validate(updated_task)
    
    async def delete(self, task_id: str) -> None:
        """Delete a task"""
        task = await self.repository.get_by_id(task_id)
        if not task:
            raise NotFoundException("Task", task_id)
        await self.repository.delete(task)
    
    async def start(self, task_id: str) -> TaskRead:
        """Start a task (mark as in progress)"""
        task = await self.repository.get_by_id(task_id)
        if not task:
            raise NotFoundException("Task", task_id)
        
        task.status = TaskStatus.IN_PROGRESS
        updated_task = await self.repository.update(task)
        return TaskRead.model_validate(updated_task)
    
    async def complete(self, task_id: str) -> TaskRead:
        """Complete a task"""
        task = await self.repository.get_by_id(task_id)
        if not task:
            raise NotFoundException("Task", task_id)
        
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.utcnow()
        updated_task = await self.repository.update(task)
        return TaskRead.model_validate(updated_task)
    
    async def cancel(self, task_id: str) -> TaskRead:
        """Cancel a task"""
        task = await self.repository.get_by_id(task_id)
        if not task:
            raise NotFoundException("Task", task_id)
        
        task.status = TaskStatus.CANCELLED
        updated_task = await self.repository.update(task)
        return TaskRead.model_validate(updated_task)
    
    async def fail(self, task_id: str, reason: Optional[str] = None) -> TaskRead:
        """Mark a task as failed"""
        task = await self.repository.get_by_id(task_id)
        if not task:
            raise NotFoundException("Task", task_id)
        
        task.status = TaskStatus.FAILED
        if reason and task.description:
            task.description = f"{task.description} (Failed: {reason})"
        elif reason:
            task.description = f"Failed: {reason}"
        updated_task = await self.repository.update(task)
        return TaskRead.model_validate(updated_task)
