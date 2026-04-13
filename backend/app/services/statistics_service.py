from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta

from sqlalchemy.orm import Session

from app.models.attention import AttentionRecord
from app.models.pomodoro import PomodoroRecord
from app.models.task import Task
from app.schemas.statistics import (
    DailyStatisticsItem,
    DetailedStatisticsResponse,
    FocusPatternItem,
    StatisticsResponse,
    TaskCompletionStats,
    WeeklyTrendItem,
)


class StatisticsService:
    def get_statistics(self, db: Session, user_id: int) -> StatisticsResponse:
        pomodoro_records = self._get_work_pomodoros(db, user_id)
        tasks = self._get_tasks(db, user_id)
        attention_records = self._get_attention_records(db, user_id)

        today = date.today()
        week_dates = [today - timedelta(days=offset) for offset in range(6, -1, -1)]
        weekly_summary = {
            single_date: {"pomodoro_count": 0, "completed_tasks": 0, "total_focus_time": 0}
            for single_date in week_dates
        }

        for record in pomodoro_records:
            record_date = self._get_record_date(record.created_at)
            if record_date in weekly_summary:
                weekly_summary[record_date]["pomodoro_count"] += 1

        for task in tasks:
            if task.status != "completed":
                continue
            completed_date = self._get_record_date(task.updated_at)
            if completed_date in weekly_summary:
                weekly_summary[completed_date]["completed_tasks"] += 1

        for record in attention_records:
            record_date = self._get_record_date(record.created_at)
            if record_date in weekly_summary:
                weekly_summary[record_date]["total_focus_time"] += record.duration

        weekly_trend = [
            WeeklyTrendItem(
                date=single_date,
                pomodoro_count=weekly_summary[single_date]["pomodoro_count"],
                completed_tasks=weekly_summary[single_date]["completed_tasks"],
                total_focus_time=weekly_summary[single_date]["total_focus_time"],
            )
            for single_date in week_dates
        ]

        average_focus_time = 0.0
        if attention_records:
            average_focus_time = round(
                sum(record.duration for record in attention_records) / len(attention_records),
                2,
            )

        return StatisticsResponse(
            pomodoro_count=len(pomodoro_records),
            completed_tasks=sum(1 for task in tasks if task.status == "completed"),
            average_focus_time=average_focus_time,
            weekly_trend=weekly_trend,
        )

    def get_detailed_statistics(
        self,
        db: Session,
        user_id: int,
        start_date: date,
        end_date: date,
    ) -> DetailedStatisticsResponse:
        pomodoro_records = [
            record
            for record in self._get_work_pomodoros(db, user_id)
            if self._is_in_range(record.created_at, start_date, end_date)
        ]
        attention_records = [
            record
            for record in self._get_attention_records(db, user_id)
            if self._is_in_range(record.created_at, start_date, end_date)
        ]
        tasks_in_range = [
            task
            for task in self._get_tasks(db, user_id)
            if self._is_in_range(task.created_at, start_date, end_date)
        ]
        # The current model does not store completed_at, so updated_at is the closest
        # available signal for when a completed task changed into its final state.
        completed_tasks_in_range = [
            task
            for task in self._get_tasks(db, user_id)
            if task.status == "completed" and self._is_in_range(task.updated_at, start_date, end_date)
        ]

        date_index = self._build_date_index(start_date, end_date)

        for record in pomodoro_records:
            date_index[self._get_record_date(record.created_at)]["pomodoro_count"] += 1

        for task in completed_tasks_in_range:
            date_index[self._get_record_date(task.updated_at)]["completed_tasks"] += 1

        for record in attention_records:
            bucket = date_index[self._get_record_date(record.created_at)]
            bucket["focus_durations"].append(record.duration)
            bucket["intensities"].append(record.intensity)

        daily_stats = []
        for single_date in self._daterange(start_date, end_date):
            bucket = date_index[single_date]
            focus_durations = bucket["focus_durations"]
            intensities = bucket["intensities"]
            average_focus_time = round(sum(focus_durations) / len(focus_durations), 2) if focus_durations else 0.0
            average_intensity = round(sum(intensities) / len(intensities), 2) if intensities else 0.0

            daily_stats.append(
                DailyStatisticsItem(
                    date=single_date,
                    pomodoro_count=bucket["pomodoro_count"],
                    completed_tasks=bucket["completed_tasks"],
                    total_focus_time=sum(focus_durations),
                    average_focus_time=average_focus_time,
                    average_intensity=average_intensity,
                )
            )

        completed_count = sum(1 for task in tasks_in_range if task.status == "completed")
        pending_count = sum(1 for task in tasks_in_range if task.status == "pending")
        in_progress_count = len(tasks_in_range) - completed_count - pending_count
        completion_rate = round((completed_count / len(tasks_in_range)) * 100, 2) if tasks_in_range else 0.0

        focus_by_hour: dict[int, dict[str, list[float] | int]] = defaultdict(
            lambda: {"session_count": 0, "durations": [], "intensities": []}
        )
        for record in attention_records:
            hour_bucket = focus_by_hour[record.created_at.hour]
            hour_bucket["session_count"] += 1
            hour_bucket["durations"].append(record.duration)
            hour_bucket["intensities"].append(record.intensity)

        focus_patterns = [
            FocusPatternItem(
                hour=hour,
                session_count=bucket["session_count"],
                total_focus_time=sum(bucket["durations"]),
                average_focus_time=round(sum(bucket["durations"]) / len(bucket["durations"]), 2),
                average_intensity=round(sum(bucket["intensities"]) / len(bucket["intensities"]), 2),
            )
            for hour, bucket in sorted(focus_by_hour.items())
        ]

        return DetailedStatisticsResponse(
            daily_stats=daily_stats,
            task_completion=TaskCompletionStats(
                total_tasks=len(tasks_in_range),
                completed_tasks=completed_count,
                pending_tasks=pending_count,
                in_progress_tasks=in_progress_count,
                completion_rate=completion_rate,
            ),
            focus_patterns=focus_patterns,
        )

    def _get_work_pomodoros(self, db: Session, user_id: int) -> list[PomodoroRecord]:
        return (
            db.query(PomodoroRecord)
            .filter(
                PomodoroRecord.user_id == user_id,
                PomodoroRecord.type == "work",
                PomodoroRecord.completed.is_(True),
            )
            .all()
        )

    def _get_attention_records(self, db: Session, user_id: int) -> list[AttentionRecord]:
        return db.query(AttentionRecord).filter(AttentionRecord.user_id == user_id).all()

    def _get_tasks(self, db: Session, user_id: int) -> list[Task]:
        return db.query(Task).filter(Task.user_id == user_id).all()

    def _build_date_index(self, start_date: date, end_date: date) -> dict[date, dict[str, list[float] | int]]:
        return {
            single_date: {
                "pomodoro_count": 0,
                "completed_tasks": 0,
                "focus_durations": [],
                "intensities": [],
            }
            for single_date in self._daterange(start_date, end_date)
        }

    def _daterange(self, start_date: date, end_date: date) -> list[date]:
        total_days = (end_date - start_date).days + 1
        return [start_date + timedelta(days=offset) for offset in range(total_days)]

    def _get_record_date(self, value: datetime) -> date:
        return value.date()

    def _is_in_range(self, value: datetime, start_date: date, end_date: date) -> bool:
        record_date = self._get_record_date(value)
        return start_date <= record_date <= end_date
