from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.exceptions import ForbiddenException, NotFoundException
from app.database.connection import get_db
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.user import Profile
from app.schemas.auth import MessageResponse
from app.schemas.chat import ConversationDetail, ConversationSummary
from app.utils.pagination import PaginatedResponse, clamp_pagination

router = APIRouter(prefix="/conversations", tags=["Conversations"])


@router.get("", response_model=PaginatedResponse[ConversationSummary])
def list_conversations(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: Profile = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    safe_page, safe_size, offset = clamp_pagination(page, page_size)
    q = db.query(Conversation).filter(Conversation.user_id == current_user.id)
    total = q.count()
    items = q.order_by(Conversation.updated_at.desc()).offset(offset).limit(safe_size).all()
    total_pages = max(1, (total + safe_size - 1) // safe_size)
    return PaginatedResponse(
        items=items,
        total=total,
        page=safe_page,
        page_size=safe_size,
        total_pages=total_pages,
    )


@router.get("/{conversation_id}", response_model=ConversationDetail)
def get_conversation(
    conversation_id: UUID,
    current_user: Profile = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise NotFoundException("Conversation not found.")
    if conv.user_id != current_user.id:
        raise ForbiddenException("You do not have access to this conversation.")

    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conv.id)
        .order_by(Message.created_at.asc())
        .all()
    )
    return ConversationDetail(
        id=conv.id,
        title=conv.title,
        language=conv.language,
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        messages=messages,
    )


@router.delete("/{conversation_id}", response_model=MessageResponse)
def delete_conversation(
    conversation_id: UUID,
    current_user: Profile = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise NotFoundException("Conversation not found.")
    if conv.user_id != current_user.id:
        raise ForbiddenException("You do not have access to this conversation.")

    db.delete(conv)
    db.commit()
    return MessageResponse(ok=True, message="Conversation deleted.")
