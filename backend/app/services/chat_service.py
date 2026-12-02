import json
from typing import Optional
from uuid import UUID
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.user import Profile
from app.schemas.chat import ChatResponse
from app.services.ai_service import ai_service
from app.services.rag_service import rag_service

LEGAL_DISCLAIMER = (
    "Information juridique à titre indicatif uniquement. Ne constitue pas un conseil "
    "juridique personnalisé et ne remplace pas la consultation d'un avocat inscrit au Barreau."
)


class ChatService:
    async def process_chat(
        self,
        db: Session,
        user: Profile,
        message_text: str,
        language: str = "fr",
        conversation_id: Optional[UUID] = None,
    ) -> ChatResponse:
        if conversation_id:
            conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
            if not conversation:
                raise NotFoundException("Conversation not found.")
            if conversation.user_id != user.id:
                raise ForbiddenException("You do not have access to this conversation.")
        else:
            title = message_text.strip()[:90] or "Nouvelle consultation"
            conversation = Conversation(user_id=user.id, title=title, language=language)
            db.add(conversation)
            db.commit()
            db.refresh(conversation)

        prior_messages = (
            db.query(Message)
            .filter(Message.conversation_id == conversation.id)
            .order_by(Message.created_at.asc())
            .all()
        )
        history = [{"role": m.role, "content": m.content} for m in prior_messages]

        rag_context, citations = rag_service.retrieve_context(db, message_text, limit=5)

        ai_result = await ai_service.generate_legal_response(
            user_message=message_text,
            language=language,
            history=history,
            rag_context=rag_context,
        )

        user_msg = Message(
            conversation_id=conversation.id,
            role="user",
            content=message_text,
            language=language,
        )
        assistant_msg = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=ai_result["content"],
            language=language,
            sources_json=json.dumps([c.model_dump() for c in citations], ensure_ascii=False),
            token_usage=ai_result.get("token_usage"),
        )
        db.add(user_msg)
        db.add(assistant_msg)
        db.commit()
        db.refresh(assistant_msg)

        return ChatResponse(
            conversation_id=conversation.id,
            message_id=assistant_msg.id,
            answer=assistant_msg.content,
            language=language,
            sources=citations,
            disclaimer=LEGAL_DISCLAIMER,
            token_usage=assistant_msg.token_usage,
        )


chat_service = ChatService()
