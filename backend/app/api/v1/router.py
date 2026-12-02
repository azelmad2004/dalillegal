from fastapi import APIRouter

from app.api.v1 import (
    admin,
    auth,
    categories,
    chat,
    conversations,
    documents,
    guides,
    legal,
    users,
)
from app.core.config import get_settings

api_router = APIRouter()


@api_router.get("/health", tags=["Health"])
def health_check():
    settings = get_settings()
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "environment": settings.APP_ENV,
    }


api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(chat.router)
api_router.include_router(conversations.router)
api_router.include_router(legal.router)
api_router.include_router(documents.router)
api_router.include_router(guides.router)
api_router.include_router(categories.router)
api_router.include_router(admin.router)
