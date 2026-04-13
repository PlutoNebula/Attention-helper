from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class SubTaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    estimated_time: Optional[int] = None
    status: str
    is_completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    priority: str = Field(..., min_length=1, max_length=50)
    deadline: Optional[datetime] = None


class TaskUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    priority: Optional[str] = Field(default=None, min_length=1, max_length=50)
    status: Optional[str] = Field(default=None, min_length=1, max_length=50)
    deadline: Optional[datetime] = None


class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    priority: str
    deadline: Optional[datetime] = None
    status: str
    created_at: datetime
    updated_at: datetime
    subtasks: List[SubTaskResponse] = []

    class Config:
        from_attributes = True


class TaskSplitRequest(BaseModel):
    task_id: int
    description: Optional[str] = None


class TaskSplitResponse(BaseModel):
    task_id: int
    subtasks: List[SubTaskResponse]
    ai_source: str
    ai_result: Optional[str] = None


class TaskDeleteResponse(BaseModel):
    message: str


class SubTaskStatusUpdateRequest(BaseModel):
    is_completed: bool
