from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


PomodoroType = Literal["work", "short_break", "long_break"]


class PomodoroCreateRequest(BaseModel):
    duration: int = Field(..., gt=0, description="本次番茄钟持续时间（分钟）")
    type: PomodoroType
    completed: bool


class PomodoroResponse(BaseModel):
    id: int
    duration: int
    type: PomodoroType
    completed: bool
    created_at: datetime

    class Config:
        from_attributes = True


class PomodoroSettingsUpdateRequest(BaseModel):
    work_duration: int = Field(..., gt=0, description="工作时长（分钟）")
    short_break: int = Field(..., gt=0, description="短休时长（分钟）")
    long_break: int = Field(..., gt=0, description="长休时长（分钟）")
    cycles: int = Field(..., gt=0, description="长休前工作轮次")


class PomodoroSettingsResponse(BaseModel):
    work_duration: int
    short_break: int
    long_break: int
    cycles: int

    class Config:
        from_attributes = True
