from fastapi import APIRouter
from app.api.auth import router as auth_router
from app.api.attention import router as attention_router
from app.api.pomodoro import router as pomodoro_router
from app.api.statistics import router as statistics_router
from app.api.tasks import router as tasks_router
from app.api.suggestions import router as suggestions_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(attention_router, prefix="/attention", tags=["attention"])
api_router.include_router(pomodoro_router, prefix="/pomodoro", tags=["pomodoro"])
api_router.include_router(statistics_router, prefix="/statistics", tags=["statistics"])
api_router.include_router(tasks_router, prefix="/tasks", tags=["tasks"])
api_router.include_router(suggestions_router, prefix="/suggestions", tags=["suggestions"])
