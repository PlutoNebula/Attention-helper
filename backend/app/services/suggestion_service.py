from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.suggestion import Suggestion
from app.models.task import Task
from app.schemas.suggestion import SuggestionResponse, TaskSuggestionResponse
from app.services.ai_service import AIService


class SuggestionService:
    def __init__(self) -> None:
        self.ai_service = AIService()

    def get_suggestions(self, db: Session, user_id: int) -> SuggestionResponse:
        tasks = (
            db.query(Task)
            .filter(Task.user_id == user_id)
            .order_by(Task.created_at.desc(), Task.id.desc())
            .all()
        )
        suggestion_records = (
            db.query(Suggestion)
            .filter(Suggestion.user_id == user_id)
            .order_by(Suggestion.created_at.desc(), Suggestion.id.desc())
            .all()
        )

        pending_tasks = [task for task in tasks if (task.status or "").lower() != "completed"]
        high_priority_tasks = [
            task for task in pending_tasks if (task.priority or "").lower() == "high"
        ]
        overdue_tasks = [task for task in pending_tasks if task.deadline is not None]
        ai_response = self.ai_service.generate_suggestions(
            {
                "tasks": [
                    {
                        "id": task.id,
                        "title": task.title,
                        "description": task.description,
                        "priority": task.priority,
                        "status": task.status,
                        "deadline": task.deadline.isoformat() if task.deadline else None,
                    }
                    for task in pending_tasks[:10]
                ],
                "recent_suggestions": [record.content for record in suggestion_records[:10] if record.content],
                "summary": {
                    "pending_count": len(pending_tasks),
                    "high_priority_count": len(high_priority_tasks),
                    "deadline_count": len(overdue_tasks),
                },
            }
        )
        parsed = ai_response["result"]

        workflow = parsed.get("workflow") or self._build_workflow_suggestions(
            pending_tasks=pending_tasks,
            high_priority_tasks=high_priority_tasks,
            suggestion_records=suggestion_records,
        )
        breaks = parsed.get("breaks") or self._build_break_suggestions(
            pending_tasks=pending_tasks,
            overdue_tasks=overdue_tasks,
            suggestion_records=suggestion_records,
        )
        priorities = parsed.get("priorities") or self._build_priority_suggestions(
            pending_tasks=pending_tasks,
            high_priority_tasks=high_priority_tasks,
            suggestion_records=suggestion_records,
        )

        self._replace_generated_suggestions(
            db=db,
            user_id=user_id,
            workflow=workflow,
            breaks=breaks,
            priorities=priorities,
        )

        return SuggestionResponse(
            workflow=workflow,
            breaks=breaks,
            priorities=priorities,
        )

    def get_task_suggestions(
        self,
        db: Session,
        user_id: int,
        task_id: int,
        context: str,
    ) -> TaskSuggestionResponse:
        task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
        if task is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

        task_prompt = (task.description or task.title or "").strip()
        ai_response = self.ai_service.generate_task_suggestions(
            {
                "task": task_prompt,
                "context": context,
                "task_id": task.id,
                "priority": task.priority,
                "deadline": task.deadline.isoformat() if task.deadline else None,
                "status": task.status,
            }
        )
        parsed = ai_response["result"]

        suggestions = parsed.get("suggestions") or []
        estimated_time = parsed.get("estimated_time") or 60
        optimal_time = parsed.get("optimal_time") or "14:00"

        self._save_task_suggestions(
            db=db,
            user_id=user_id,
            task_id=task.id,
            suggestions=suggestions,
            estimated_time=estimated_time,
            optimal_time=optimal_time,
        )

        return TaskSuggestionResponse(
            suggestions=suggestions,
            estimated_time=estimated_time,
            optimal_time=optimal_time,
            ai_source=ai_response["source"],
            ai_result=ai_response["raw_output"],
        )

    def _build_workflow_suggestions(
        self,
        pending_tasks: list[Task],
        high_priority_tasks: list[Task],
        suggestion_records: list[Suggestion],
    ) -> list[str]:
        workflow = []

        if high_priority_tasks:
            workflow.append(f"优先推进 {len(high_priority_tasks)} 个高优先级任务，先做影响结果最大的部分。")
        if pending_tasks:
            workflow.append("将当前任务拆分成 30-60 分钟内可完成的小步骤，降低启动阻力。")
        workflow.append("建议使用番茄钟或固定专注时段，保持稳定的工作节奏。")

        historical = self._extract_recent_contents(suggestion_records, "workflow")
        workflow.extend(historical[:1])

        return self._dedupe_keep_order(workflow)[:3]

    def _build_break_suggestions(
        self,
        pending_tasks: list[Task],
        overdue_tasks: list[Task],
        suggestion_records: list[Suggestion],
    ) -> list[str]:
        breaks = [
            "每 25-40 分钟休息 5 分钟，连续深度工作后安排一次较长休息。",
            "如果注意力开始下降，先切换到更小、更明确的动作再继续推进。",
        ]
        if overdue_tasks:
            breaks.insert(0, "当前存在有截止时间的任务，建议用短休息维持节奏，避免长时间中断。")
        elif pending_tasks:
            breaks.insert(0, "任务较多时，休息前先记录下一步动作，回来后更容易恢复状态。")

        historical = self._extract_recent_contents(suggestion_records, "break")
        breaks.extend(historical[:1])

        return self._dedupe_keep_order(breaks)[:3]

    def _build_priority_suggestions(
        self,
        pending_tasks: list[Task],
        high_priority_tasks: list[Task],
        suggestion_records: list[Suggestion],
    ) -> list[str]:
        priorities = [task.title for task in high_priority_tasks[:3]]
        if not priorities:
            priorities = [task.title for task in pending_tasks[:3]]

        if not priorities:
            historical = self._extract_recent_contents(suggestion_records, "priority")
            priorities = historical[:3]

        if not priorities:
            priorities = ["当前没有待处理任务，建议先创建一个明确、可执行的小目标。"]

        return self._dedupe_keep_order(priorities)[:3]

    def _replace_generated_suggestions(
        self,
        db: Session,
        user_id: int,
        workflow: list[str],
        breaks: list[str],
        priorities: list[str],
    ) -> None:
        generated_types = ["workflow", "break", "priority"]
        (
            db.query(Suggestion)
            .filter(Suggestion.user_id == user_id, Suggestion.type.in_(generated_types))
            .delete(synchronize_session=False)
        )

        for content in workflow:
            db.add(Suggestion(user_id=user_id, type="workflow", content=content))
        for content in breaks:
            db.add(Suggestion(user_id=user_id, type="break", content=content))
        for content in priorities:
            db.add(Suggestion(user_id=user_id, type="priority", content=content))

        db.commit()

    def _save_task_suggestions(
        self,
        db: Session,
        user_id: int,
        task_id: int,
        suggestions: list[str],
        estimated_time: int,
        optimal_time: str,
    ) -> None:
        (
            db.query(Suggestion)
            .filter(Suggestion.user_id == user_id, Suggestion.type == f"task:{task_id}")
            .delete(synchronize_session=False)
        )

        for content in suggestions:
            db.add(Suggestion(user_id=user_id, type=f"task:{task_id}", content=content))

        db.add(
            Suggestion(
                user_id=user_id,
                type=f"task-meta:{task_id}",
                content=f"estimated_time={estimated_time};optimal_time={optimal_time}",
            )
        )
        db.commit()

    def _extract_recent_contents(self, records: list[Suggestion], suggestion_type: str) -> list[str]:
        return [record.content for record in records if record.type == suggestion_type and record.content]

    def _dedupe_keep_order(self, items: list[str]) -> list[str]:
        seen: set[str] = set()
        result: list[str] = []
        for item in items:
            value = str(item or "").strip()
            if not value or value in seen:
                continue
            seen.add(value)
            result.append(value)
        return result
