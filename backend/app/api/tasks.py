from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.task import (
    SubTaskResponse,
    SubTaskStatusUpdateRequest,
    TaskCreateRequest,
    TaskDeleteResponse,
    TaskResponse,
    TaskSplitRequest,
    TaskSplitResponse,
    TaskUpdateRequest,
)
from app.services.task_service import TaskService

router = APIRouter()
task_service = TaskService()


@router.post("", response_model=TaskResponse)
def create_task(
    data: TaskCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return task_service.create_task(db, current_user.id, data)


@router.get("", response_model=List[TaskResponse])
def get_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return task_service.get_tasks(db, current_user.id)


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    data: TaskUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return task_service.update_task(db, current_user.id, task_id, data)


@router.delete("/{task_id}", response_model=TaskDeleteResponse)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return task_service.delete_task(db, current_user.id, task_id)


@router.post("/split", response_model=TaskSplitResponse)
def split_task(
    data: TaskSplitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task, ai_source, ai_result = task_service.split_task(db, current_user.id, data.task_id, data.description)
    return TaskSplitResponse(task_id=task.id, subtasks=task.subtasks, ai_source=ai_source, ai_result=ai_result)


@router.put("/subtasks/{subtask_id}/status", response_model=SubTaskResponse)
def update_subtask_status(
    subtask_id: int,
    data: SubTaskStatusUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return task_service.update_subtask_status(db, current_user.id, subtask_id, data)
