import uuid
from datetime import date
from typing import Optional
from sqlalchemy import Boolean, Date, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin


class LegalSource(Base, TimestampMixin):
    __tablename__ = "legal_sources"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    code_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    source_type: Mapped[str] = mapped_column(String(60), nullable=False, default="legislation")
    jurisdiction: Mapped[str] = mapped_column(String(60), nullable=False, default="Morocco")
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    publication_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    verified_at: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    articles = relationship("LegalArticle", back_populates="source", cascade="all, delete-orphan")
