from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.legal import LegalSearchResponse, LegalSearchResult, LegalSourceOut
from app.services.legal_search_service import legal_search_service
from app.utils.pagination import PaginatedResponse, clamp_pagination

router = APIRouter(prefix="/legal", tags=["Legal Knowledge Base"])


@router.get("/search", response_model=LegalSearchResponse)
def search_legal_articles(
    q: str = Query(min_length=2, max_length=200),
    limit: int = Query(default=20, ge=1, le=50),
    db: Session = Depends(get_db),
):
    articles = legal_search_service.search_articles(db=db, query=q, limit=limit)
    items = [
        LegalSearchResult(
            article_id=art.id,
            source_id=art.source_id,
            source_title=art.source.title,
            code_reference=art.source.code_reference,
            article_number=art.article_number,
            title=art.title,
            excerpt=art.content[:320],
            verified_at=art.source.verified_at,
        )
        for art in articles
    ]
    return LegalSearchResponse(query=q, total=len(items), items=items)


@router.get("/sources", response_model=PaginatedResponse[LegalSourceOut])
def list_legal_sources(
    verified_only: bool = Query(default=False),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    safe_page, safe_size, offset = clamp_pagination(page, page_size)
    items, total = legal_search_service.list_sources(
        db=db, verified_only=verified_only, offset=offset, limit=safe_size
    )
    total_pages = max(1, (total + safe_size - 1) // safe_size)
    return PaginatedResponse(
        items=items,
        total=total,
        page=safe_page,
        page_size=safe_size,
        total_pages=total_pages,
    )
