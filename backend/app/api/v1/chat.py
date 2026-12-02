from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.connection import get_db
from app.models.user import Profile
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import chat_service

router = APIRouter(prefix="/chat", tags=["AI Legal Assistant"])


@router.post("", response_model=ChatResponse)
async def send_chat_message(
    payload: ChatRequest,
    current_user: Profile = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return await chat_service.process_chat(
        db=db,
        user=current_user,
        message_text=payload.message,
        language=payload.language,
        conversation_id=payload.conversation_id,
    )
