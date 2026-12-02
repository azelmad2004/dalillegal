from typing import List
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.models.legal_article import LegalArticle
from app.models.legal_source import LegalSource


class LegalSearchService:
    def search_articles(self, db: Session, query: str, limit: int = 20) -> List[LegalArticle]:
        cleaned = query.strip()
        if not cleaned:
            return []
        pattern = f"%{cleaned}%"
        return (
            db.query(LegalArticle)
            .options(joinedload(LegalArticle.source))
            .join(LegalSource)
            .filter(
                or_(
                    LegalArticle.content.ilike(pattern),
                    LegalArticle.title.ilike(pattern),
                    LegalArticle.article_number.ilike(pattern),
                    LegalSource.title.ilike(pattern),
                    LegalSource.code_reference.ilike(pattern),
                )
            )
            .limit(limit)
            .all()
        )

    def list_sources(self, db: Session, verified_only: bool = False, offset: int = 0, limit: int = 20):
        q = db.query(LegalSource)
        if verified_only:
            q = q.filter(LegalSource.is_verified.is_(True))
        total = q.count()
        items = q.order_by(LegalSource.created_at.desc()).offset(offset).limit(limit).all()
        return items, total


legal_search_service = LegalSearchService()
