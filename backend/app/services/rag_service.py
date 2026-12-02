import re
from typing import List, Tuple
from sqlalchemy.orm import Session

from app.schemas.chat import LegalCitation
from app.services.legal_search_service import legal_search_service


class RAGService:
    """
    Retrieval-Augmented Generation interface.
    Currently performs keyword/full-text retrieval over verified LegalArticle records
    and is structured to support pgvector semantic embeddings in PostgreSQL.
    """

    def retrieve_context(self, db: Session, query: str, limit: int = 5) -> Tuple[str, List[LegalCitation]]:
        tokens = [t for t in re.split(r"\W+", query) if len(t) >= 3][:6]
        seen_ids = set()
        matched_articles = []

        for token in tokens:
            for art in legal_search_service.search_articles(db, token, limit=limit):
                if art.id not in seen_ids:
                    seen_ids.add(art.id)
                    matched_articles.append(art)
                if len(matched_articles) >= limit:
                    break
            if len(matched_articles) >= limit:
                break

        if not matched_articles:
            return "", []

        context_lines = []
        citations: List[LegalCitation] = []
        for art in matched_articles:
            source = art.source
            context_lines.append(
                f"[{source.code_reference} - {art.article_number}] {art.content[:600]}"
            )
            citations.append(
                LegalCitation(
                    source_title=source.title,
                    code_reference=source.code_reference,
                    article_number=art.article_number,
                    source_url=source.source_url,
                )
            )

        return "\n\n".join(context_lines), citations


rag_service = RAGService()
