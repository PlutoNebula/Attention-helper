from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.base import Base

class PomodoroRecord(Base):
    __tablename__ = "pomodoro_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    duration = Column(Integer, nullable=False)
    type = Column(String(50), nullable=False)
    completed = Column(Boolean, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="pomodoro_records")

class PomodoroSettings(Base):
    __tablename__ = "pomodoro_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    work_duration = Column(Integer, default=25)
    short_break = Column(Integer, default=5)
    long_break = Column(Integer, default=15)
    cycles = Column(Integer, default=4)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="pomodoro_settings")