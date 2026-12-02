from typing import Optional
from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import extract_bearer_token
from app.database.connection import get_db
from app.models.user import Profile
from app.schemas.auth import AuthResponse, LoginRequest, MessageResponse, RegisterRequest
from app.schemas.user import UserProfileResponse
from app.services.auth_service import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse)
async def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    return await auth_service.register_user(
        db=db,
        email=payload.email,
        password=payload.password,
        full_name=payload.full_name,
        preferred_language=payload.preferred_language,
    )


@router.post("/login", response_model=AuthResponse)
async def login(payload: LoginRequest, db: Session = Depends(get_db)):
    return await auth_service.login_user(db=db, email=payload.email, password=payload.password)


@router.post("/logout", response_model=MessageResponse)
async def logout(authorization: Optional[str] = Header(default=None)):
    if authorization:
        token = extract_bearer_token(authorization)
        await auth_service.logout_user(token)
    return MessageResponse(ok=True, message="Logged out successfully.")


@router.get("/me", response_model=UserProfileResponse)
async def me(current_user: Profile = Depends(get_current_user)):
    return current_user
