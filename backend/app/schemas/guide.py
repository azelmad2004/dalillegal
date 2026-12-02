from datetime import date, datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    name_ar: Optional[str] = None
    slug: str
    description: Optional[str] = None
    display_order: int


class GuideCreate(BaseModel):
    category_id: Optional[UUID] = None
    title: str = Field(min_length=3, max_length=255)
    slug: str = Field(min_length=2, max_length=160)
    summary: str = Field(min_length=10, max_length=1000)
    content: str = Field(min_length=20)
    language: str = Field(default="fr", pattern="^(fr|ar|ary|en)$")
    status: str = Field(default="draft", pattern="^(draft|published)$")
    reading_time_minutes: int = Field(default=5, ge=1, le=60)
    source_reference: Optional[str] = Field(default=None, max_length=255)
    verified_at: Optional[date] = None
    published_at: Optional[date] = None
    is_featured: bool = False


class GuideUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=255)
    summary: Optional[str] = Field(default=None, min_length=10, max_length=1000)
    content: Optional[str] = Field(default=None, min_length=20)
    status: Optional[str] = Field(default=None, pattern="^(draft|published)$")
    source_reference: Optional[str] = Field(default=None, max_length=255)
    verified_at: Optional[date] = None
    is_featured: Optional[bool] = None


class GuideOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    category_id: Optional[UUID] = None
    title: str
    slug: str
    summary: str
    content: str
    language: str
    status: str
    reading_time_minutes: int
    source_reference: Optional[str] = None
    verified_at: Optional[date] = None
    published_at: Optional[date] = None
    is_featured: bool
    created_at: datetime
