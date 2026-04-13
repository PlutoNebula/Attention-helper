from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.statistics import (
    DetailedStatisticsResponse,
    StatisticsResponse,
)
from app.services.statistics_service import StatisticsService

router = APIRouter()
statistics_service = StatisticsService()


@router.get("", response_model=StatisticsResponse)
def get_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return statistics_service.get_statistics(db, current_user.id)


@router.get("/detailed", response_model=DetailedStatisticsResponse)
def get_detailed_statistics(
    start_date: date = Query(..., description="统计开始日期"),
    end_date: date = Query(..., description="统计结束日期"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if end_date < start_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="end_date must be greater than or equal to start_date",
        )

    return statistics_service.get_detailed_statistics(
        db,
        current_user.id,
        start_date,
        end_date,
    )
