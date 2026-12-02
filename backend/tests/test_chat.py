from unittest.mock import AsyncMock, patch
from app.models.conversation import Conversation


def test_chat_success_with_mocked_ai(auth_client):
    with patch(
        "app.services.ai_service.ai_service.generate_legal_response",
        new=AsyncMock(
            return_value={
                "content": "Selon l'article 7 de la Loi 67-12, la caution est plafonnée à 2 mois.",
                "token_usage": 120,
            }
        ),
    ):
        resp = auth_client.post(
            "/api/v1/chat",
            json={"message": "Quelle est la limite de la caution ?", "language": "fr"},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert "Loi 67-12" in data["answer"]
    assert "disclaimer" in data


def test_conversation_ownership_enforced(auth_client, db_session, other_user):
    conv = Conversation(user_id=other_user.id, title="Private", language="fr")
    db_session.add(conv)
    db_session.commit()
    db_session.refresh(conv)

    resp = auth_client.get(f"/api/v1/conversations/{conv.id}")
    assert resp.status_code == 403
