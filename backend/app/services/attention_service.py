from typing import List

from sqlalchemy.orm import Session

from app.models.attention import AttentionRecord
from app.schemas.attention import AttentionAnalysisResponse, AttentionCreateRequest
from app.services.ai_service import AIService


class AttentionService:
    def __init__(self) -> None:
        self.ai_service = AIService()

    def record_attention(self, db: Session, user_id: int, data: AttentionCreateRequest) -> AttentionRecord:
        record_data = {
            "user_id": user_id,
            "duration": data.duration,
            "intensity": data.intensity,
            "activity": data.activity,
        }
        if data.created_at is not None:
            record_data["created_at"] = data.created_at

        record = AttentionRecord(**record_data)
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def get_attention_history(self, db: Session, user_id: int) -> List[AttentionRecord]:
        return (
            db.query(AttentionRecord)
            .filter(AttentionRecord.user_id == user_id)
            .order_by(AttentionRecord.created_at.desc())
            .all()
        )

    def analyze_attention(self, db: Session, user_id: int) -> AttentionAnalysisResponse:
        records = self.get_attention_history(db, user_id)

        if not records:
            return AttentionAnalysisResponse(
                average_intensity=0.0,
                peak_times=[],
                recommendations=["暂无注意力数据，请先记录注意力数据。"],
                ai_source="empty",
                ai_result=None,
            )

        average_intensity = sum(record.intensity for record in records) / len(records)
        payload_records = []

        hour_buckets: dict[int, List[float]] = {}
        for record in records:
            hour = record.created_at.hour
            hour_buckets.setdefault(hour, []).append(record.intensity)
            payload_records.append(
                {
                    "time": record.created_at.isoformat(),
                    "intensity": record.intensity,
                    "duration": record.duration,
                    "activity": record.activity,
                }
            )

        ranked_hours = sorted(
            hour_buckets.items(),
            key=lambda item: sum(item[1]) / len(item[1]),
            reverse=True,
        )

        peak_times = [f"{hour:02d}:00-{(hour + 1) % 24:02d}:00" for hour, _ in ranked_hours[:3]]
        ai_response = self.ai_service.analyze_attention({"records": payload_records})

        return AttentionAnalysisResponse(
            average_intensity=round(average_intensity, 2),
            peak_times=peak_times,
            recommendations=ai_response["result"]["recommendations"],
            ai_source=ai_response["source"],
            ai_result=ai_response["raw_output"],
        )
