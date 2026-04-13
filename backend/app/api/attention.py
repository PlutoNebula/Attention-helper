from fastapi import APIRouter, Depends
from typing import List
from app.schemas.attention import AttentionCreateRequest, AttentionResponse, AttentionAnalysisResponse
from app.services.attention_service import AttentionService
from app.api.auth import get_current_user
from app.core.database import get_db
from app.models.user import User
from sqlalchemy.orm import Session

router = APIRouter()
attention_service = AttentionService()

@router.post("", response_model=AttentionResponse)
def record_attention(
    data: AttentionCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return attention_service.record_attention(db, current_user.id, data)

@router.get("", response_model=List[AttentionResponse])
def get_attention_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return attention_service.get_attention_history(db, current_user.id)

@router.get("/analysis", response_model=AttentionAnalysisResponse)
def get_attention_analysis(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return attention_service.analyze_attention(db, current_user.id)
