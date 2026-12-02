from app.models.legal_article import LegalArticle
from app.models.legal_source import LegalSource


def test_legal_search_returns_matching_articles(client, db_session):
    source = LegalSource(
        title="Code du Travail",
        code_reference="Loi 65-99",
        source_type="legislation",
        is_verified=True,
    )
    db_session.add(source)
    db_session.flush()

    article = LegalArticle(
        source_id=source.id,
        article_number="Article 62",
        title="Entretien préalable",
        content="Avant le licenciement du salarié, il doit pouvoir se défendre.",
        language="fr",
    )
    db_session.add(article)
    db_session.commit()

    resp = client.get("/api/v1/legal/search?q=licenciement")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["items"][0]["article_number"] == "Article 62"
