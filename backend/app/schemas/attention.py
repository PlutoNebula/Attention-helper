from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class AttentionCreateRequest(BaseModel):
    duration: int = Field(..., gt=0, description="持续时间（分钟）")
    intensity: float = Field(..., ge=0, le=1, description="注意力强度（0-1）")
    activity: str = Field(..., description="当前活动")
    created_at: Optional[datetime] = Field(default=None, description="创建时间，不传则使用当前时间")


class AttentionResponse(BaseModel):
    id: int
    duration: int
    intensity: float
    activity: str
    created_at: datetime

    class Config:
        from_attributes = True


class AttentionAnalysisResponse(BaseModel):
    average_intensity: float
    peak_times: List[str]
    recommendations: List[str]
    ai_source: str
    ai_result: Optional[str] = None
