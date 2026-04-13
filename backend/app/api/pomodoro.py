from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.pomodoro import (
    PomodoroCreateRequest,
    PomodoroResponse,
    PomodoroSettingsResponse,
    PomodoroSettingsUpdateRequest,
)
from app.services.pomodoro_service import PomodoroService

router = APIRouter()
pomodoro_service = PomodoroService()


@router.post("", response_model=PomodoroResponse)
def record_pomodoro(
    data: PomodoroCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return pomodoro_service.record_pomodoro(db, current_user.id, data)


@router.get("", response_model=List[PomodoroResponse])
def get_pomodoro_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return pomodoro_service.get_pomodoro_history(db, current_user.id)


@router.get("/settings", response_model=PomodoroSettingsResponse)
def get_pomodoro_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return pomodoro_service.get_pomodoro_settings(db, current_user.id)


@router.put("/settings", response_model=PomodoroSettingsResponse)
def update_pomodoro_settings(
    data: PomodoroSettingsUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return pomodoro_service.update_pomodoro_settings(db, current_user.id, data)
