from __future__ import annotations

from typing import List

from sqlalchemy.orm import Session

from app.models.pomodoro import PomodoroRecord, PomodoroSettings
from app.schemas.pomodoro import PomodoroCreateRequest, PomodoroSettingsUpdateRequest


class PomodoroService:
    def record_pomodoro(self, db: Session, user_id: int, data: PomodoroCreateRequest) -> PomodoroRecord:
        record = PomodoroRecord(
            user_id=user_id,
            duration=data.duration,
            type=data.type,
            completed=data.completed,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def get_pomodoro_history(self, db: Session, user_id: int) -> List[PomodoroRecord]:
        return (
            db.query(PomodoroRecord)
            .filter(PomodoroRecord.user_id == user_id)
            .order_by(PomodoroRecord.created_at.desc(), PomodoroRecord.id.desc())
            .all()
        )

    def get_pomodoro_settings(self, db: Session, user_id: int) -> PomodoroSettings:
        return self._get_or_create_settings(db, user_id)

    def update_pomodoro_settings(
        self,
        db: Session,
        user_id: int,
        data: PomodoroSettingsUpdateRequest,
    ) -> PomodoroSettings:
        settings = self._get_or_create_settings(db, user_id)
        settings.work_duration = data.work_duration
        settings.short_break = data.short_break
        settings.long_break = data.long_break
        settings.cycles = data.cycles
        db.add(settings)
        db.commit()
        db.refresh(settings)
        return settings

    def _get_or_create_settings(self, db: Session, user_id: int) -> PomodoroSettings:
        settings = db.query(PomodoroSettings).filter(PomodoroSettings.user_id == user_id).first()
        if settings is not None:
            return settings

        settings = PomodoroSettings(user_id=user_id)
        db.add(settings)
        db.commit()
        db.refresh(settings)
        return settings
