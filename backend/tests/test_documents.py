def test_list_templates(client):
    resp = client.get("/api/v1/documents/templates")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) >= 5


def test_generate_document_invalid_input(auth_client):
    resp = auth_client.post(
        "/api/v1/documents/generate",
        json={
            "template_slug": "bail-habitation",
            "title": "Mon Bail",
            "fields": {"bailleur_nom": "Ahmed"},
        },
    )
    assert resp.status_code == 422


def test_generate_and_download_pdf(auth_client):
    resp = auth_client.post(
        "/api/v1/documents/generate",
        json={
            "template_slug": "mise-en-demeure",
            "title": "Mise en demeure loyer",
            "fields": {
                "expediteur_nom": "Karim",
                "destinataire_nom": "Société X",
                "objet": "Loyer impayé",
                "delai_jours": "15",
            },
        },
    )
    assert resp.status_code == 200
    doc_id = resp.json()["id"]

    pdf_resp = auth_client.get(f"/api/v1/documents/{doc_id}/pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")
