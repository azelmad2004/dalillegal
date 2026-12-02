import uuid
from typing import Optional
from sqlalchemy import ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin


class LegalArticle(Base, TimestampMixin):
    __tablename__ = "legal_articles"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("legal_sources.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    article_number: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    title: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str] = mapped_column(String(10), nullable=False, default="fr")
    # Optional serialized embedding or pgvector column managed in PostgreSQL migration
    embedding_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    source = relationship("LegalSource", back_populates="articles")
