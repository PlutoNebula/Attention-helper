from typing import List, Optional

from pydantic import BaseModel, Field


class SuggestionResponse(BaseModel):
    workflow: List[str]
    breaks: List[str]
    priorities: List[str]


class TaskSuggestionRequest(BaseModel):
    task_id: int
    context: str = Field(default="")


class TaskSuggestionResponse(BaseModel):
    suggestions: List[str]
    estimated_time: int
    optimal_time: str
    ai_source: str
    ai_result: Optional[str] = None
