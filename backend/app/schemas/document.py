from datetime import datetime
from typing import Any, Dict, List
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class DocumentTemplateOut(BaseModel):
    slug: str
    title: str
    category: str
    description: str
    required_fields: List[str]
    disclaimer: str


class DocumentGenerateRequest(BaseModel):
    template_slug: str = Field(min_length=2, max_length=120)
    title: str = Field(min_length=3, max_length=255)
    fields: Dict[str, Any] = Field(default_factory=dict)


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    template_slug: str
    title: str
    rendered_text: str
    created_at: datetime
    disclaimer: str = (
        "Modèle généré automatiquement à titre indicatif — relecture par un professionnel "
        "du droit recommandée avant signature ou dépôt."
    )
