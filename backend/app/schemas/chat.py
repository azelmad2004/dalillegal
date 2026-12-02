from datetime import datetime
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=4000)
    conversation_id: Optional[UUID] = None
    language: str = Field(default="fr", pattern="^(fr|ar|ary|en)$")


class LegalCitation(BaseModel):
    source_title: str
    code_reference: str
    article_number: Optional[str] = None
    source_url: Optional[str] = None


class ChatResponse(BaseModel):
    conversation_id: UUID
    message_id: UUID
    answer: str
    language: str
    sources: List[LegalCitation] = []
    disclaimer: str
    token_usage: Optional[int] = None


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    role: str
    content: str
    language: str
    sources_json: Optional[str] = None
    created_at: datetime


class ConversationSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    language: str
    created_at: datetime
    updated_at: datetime


class ConversationDetail(ConversationSummary):
    messages: List[MessageOut] = []
