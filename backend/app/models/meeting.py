"""Meeting ORM model."""
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, Integer, Float, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
import enum


class MeetingStatus(str, enum.Enum):
    UPLOADING = "uploading"
    PROCESSING = "processing"
    TRANSCRIBING = "transcribing"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    FAILED = "failed"


class Meeting(Base):
    __tablename__ = "meetings"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(
        String(50), default=MeetingStatus.COMPLETED.value
    )
    audio_path: Mapped[str] = mapped_column(String(500), nullable=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    # AI-generated fields
    summary_short: Mapped[str] = mapped_column(Text, nullable=True)
    summary_detailed: Mapped[str] = mapped_column(Text, nullable=True)
    productivity_score: Mapped[float] = mapped_column(Float, nullable=True)
    sentiment_overall: Mapped[str] = mapped_column(String(50), nullable=True)  # positive/neutral/negative
    participant_count: Mapped[int] = mapped_column(Integer, default=0)
    processing_time_ms: Mapped[int] = mapped_column(Integer, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    user = relationship("User", back_populates="meetings")
    transcripts = relationship("Transcript", back_populates="meeting", lazy="selectin", order_by="Transcript.start_time")
    action_items = relationship("ActionItem", back_populates="meeting", lazy="selectin")
    decisions = relationship("Decision", back_populates="meeting", lazy="selectin")
    topics = relationship("MeetingTopic", back_populates="meeting", lazy="selectin")
    risks = relationship("Risk", back_populates="meeting", lazy="selectin")
    embeddings = relationship("Embedding", back_populates="meeting", lazy="noload")
