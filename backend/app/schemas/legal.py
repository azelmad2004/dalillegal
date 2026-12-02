from datetime import date, datetime
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class LegalSourceCreate(BaseModel):
    title: str = Field(min_length=3, max_length=300)
    code_reference: str = Field(min_length=2, max_length=120)
    source_type: str = Field(default="legislation", max_length=60)
    jurisdiction: str = Field(default="Morocco", max_length=60)
    source_url: Optional[str] = Field(default=None, max_length=500)
    publication_date: Optional[date] = None
    verified_at: Optional[date] = None
    summary: Optional[str] = None
    is_verified: bool = False


class LegalSourceUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=300)
    code_reference: Optional[str] = Field(default=None, min_length=2, max_length=120)
    source_url: Optional[str] = Field(default=None, max_length=500)
    verified_at: Optional[date] = None
    summary: Optional[str] = None
    is_verified: Optional[bool] = None


class LegalSourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    code_reference: str
    source_type: str
    jurisdiction: str
    source_url: Optional[str] = None
    publication_date: Optional[date] = None
    verified_at: Optional[date] = None
    summary: Optional[str] = None
    is_verified: bool
    created_at: datetime


class LegalSearchResult(BaseModel):
    article_id: UUID
    source_id: UUID
    source_title: str
    code_reference: str
    article_number: str
    title: Optional[str] = None
    excerpt: str
    verified_at: Optional[date] = None


class LegalSearchResponse(BaseModel):
    query: str
    total: int
    items: List[LegalSearchResult]
