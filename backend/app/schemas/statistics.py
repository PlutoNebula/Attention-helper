from __future__ import annotations

from datetime import date
from typing import List

from pydantic import BaseModel, Field, model_validator


class WeeklyTrendItem(BaseModel):
    date: date
    pomodoro_count: int
    completed_tasks: int
    total_focus_time: int


class StatisticsResponse(BaseModel):
    pomodoro_count: int
    completed_tasks: int
    average_focus_time: float
    weekly_trend: List[WeeklyTrendItem]


class DetailedStatisticsQuery(BaseModel):
    start_date: date = Field(..., description="统计开始日期")
    end_date: date = Field(..., description="统计结束日期")

    @model_validator(mode="after")
    def validate_date_range(self) -> "DetailedStatisticsQuery":
        if self.end_date < self.start_date:
            raise ValueError("end_date must be greater than or equal to start_date")
        return self


class DailyStatisticsItem(BaseModel):
    date: date
    pomodoro_count: int
    completed_tasks: int
    total_focus_time: int
    average_focus_time: float
    average_intensity: float


class TaskCompletionStats(BaseModel):
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    in_progress_tasks: int
    completion_rate: float


class FocusPatternItem(BaseModel):
    hour: int
    session_count: int
    total_focus_time: int
    average_focus_time: float
    average_intensity: float


class DetailedStatisticsResponse(BaseModel):
    daily_stats: List[DailyStatisticsItem]
    task_completion: TaskCompletionStats
    focus_patterns: List[FocusPatternItem]
