"""Embedding ORM model — stores vector embeddings for semantic search."""
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, Integer, ForeignKey, Text, LargeBinary
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class Embedding(Base):
    __tablename__ = "embeddings"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    meeting_id: Mapped[int] = mapped_column(ForeignKey("meetings.id"), nullable=False, index=True)
    chunk_text: Mapped[str] = mapped_column(Text, nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    embedding_blob: Mapped[bytes] = mapped_column(LargeBinary, nullable=True)  # serialized numpy array
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    meeting = relationship("Meeting", back_populates="embeddings")
