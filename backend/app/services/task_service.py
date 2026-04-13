from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, selectinload

from app.models.subtask import SubTask
from app.models.task import Task
from app.schemas.task import SubTaskStatusUpdateRequest, TaskCreateRequest, TaskUpdateRequest
from app.services.ai_service import AIService


class TaskService:
    def __init__(self) -> None:
        self.ai_service = AIService()

    def create_task(self, db: Session, user_id: int, data: TaskCreateRequest) -> Task:
        task = Task(
            user_id=user_id,
            title=data.title,
            description=data.description,
            priority=data.priority,
            deadline=data.deadline,
            status="pending",
        )
        db.add(task)
        db.commit()
        return self._get_task_or_404(db, task.id, user_id)

    def get_tasks(self, db: Session, user_id: int) -> list[Task]:
        return (
            db.query(Task)
            .options(selectinload(Task.subtasks))
            .filter(Task.user_id == user_id)
            .order_by(Task.created_at.desc(), Task.id.desc())
            .all()
        )

    def update_task(self, db: Session, user_id: int, task_id: int, data: TaskUpdateRequest) -> Task:
        task = self._get_task_or_404(db, task_id, user_id)

        updates = data.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(task, field, value)

        db.add(task)
        db.commit()
        return self._get_task_or_404(db, task_id, user_id)

    def delete_task(self, db: Session, user_id: int, task_id: int) -> dict[str, str]:
        task = self._get_task_or_404(db, task_id, user_id)
        db.delete(task)
        db.commit()
        return {"message": "Task deleted successfully"}

    def split_task(
        self,
        db: Session,
        user_id: int,
        task_id: int,
        description: str | None = None,
    ) -> tuple[Task, str, str | None]:
        task = self._get_task_or_404(db, task_id, user_id)
        split_source = (description or task.description or task.title or "").strip()

        if not split_source:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Task description is required for splitting",
            )

        ai_response = self.ai_service.split_task({"description": split_source, "task_id": task.id})
        subtasks_data = ai_response["result"].get("subtasks", [])
        if not subtasks_data:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="AI workflow did not return subtasks",
            )

        (
            db.query(SubTask)
            .filter(SubTask.task_id == task.id)
            .delete(synchronize_session=False)
        )

        for item in subtasks_data:
            subtask = SubTask(
                task_id=task.id,
                title=item["title"],
                description=item.get("description"),
                estimated_time=item.get("estimated_time"),
                status="pending",
            )
            db.add(subtask)

        db.commit()
        return self._get_task_or_404(db, task_id, user_id), ai_response["source"], ai_response["raw_output"]

    def update_subtask_status(
        self,
        db: Session,
        user_id: int,
        subtask_id: int,
        data: SubTaskStatusUpdateRequest,
    ) -> SubTask:
        subtask = (
            db.query(SubTask)
            .join(Task, SubTask.task_id == Task.id)
            .filter(SubTask.id == subtask_id, Task.user_id == user_id)
            .first()
        )

        if subtask is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subtask not found")

        subtask.status = "completed" if data.is_completed else "pending"
        db.add(subtask)
        db.commit()
        db.refresh(subtask)
        return subtask

    def _get_task_or_404(self, db: Session, task_id: int, user_id: int) -> Task:
        task = (
            db.query(Task)
            .options(selectinload(Task.subtasks))
            .filter(Task.id == task_id, Task.user_id == user_id)
            .first()
        )

        if task is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

        return task
