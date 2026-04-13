from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.suggestion import SuggestionResponse, TaskSuggestionRequest, TaskSuggestionResponse
from app.services.suggestion_service import SuggestionService

router = APIRouter()
suggestion_service = SuggestionService()


@router.get("", response_model=SuggestionResponse)
def get_suggestions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return suggestion_service.get_suggestions(db, current_user.id)


@router.post("/task", response_model=TaskSuggestionResponse)
def get_task_suggestions(
    data: TaskSuggestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return suggestion_service.get_task_suggestions(db, current_user.id, data.task_id, data.context)
