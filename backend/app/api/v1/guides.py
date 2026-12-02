from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.database.connection import get_db
from app.models.category import Category
from app.models.guide import Guide
from app.schemas.guide import GuideOut
from app.utils.pagination import PaginatedResponse, clamp_pagination

router = APIRouter(prefix="/guides", tags=["Legal Guides"])


@router.get("", response_model=PaginatedResponse[GuideOut])
def list_guides(
    category: Optional[str] = Query(default=None),
    q: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    safe_page, safe_size, offset = clamp_pagination(page, page_size)
    query = db.query(Guide).filter(Guide.status == "published")
    if category:
        cat = db.query(Category).filter(Category.slug == category).first()
        if cat:
            query = query.filter(Guide.category_id == cat.id)
        else:
            return PaginatedResponse(items=[], total=0, page=safe_page, page_size=safe_size, total_pages=1)
    if q:
        pattern = f"%{q.strip()}%"
        query = query.filter(Guide.title.ilike(pattern) | Guide.summary.ilike(pattern))

    total = query.count()
    items = query.order_by(Guide.published_at.desc(), Guide.created_at.desc()).offset(offset).limit(safe_size).all()
    total_pages = max(1, (total + safe_size - 1) // safe_size)
    return PaginatedResponse(
        items=items,
        total=total,
        page=safe_page,
        page_size=safe_size,
        total_pages=total_pages,
    )


@router.get("/{slug}", response_model=GuideOut)
def get_guide_by_slug(slug: str, db: Session = Depends(get_db)):
    guide = db.query(Guide).filter(Guide.slug == slug, Guide.status == "published").first()
    if not guide:
        raise NotFoundException("Guide not found.")
    return guide
