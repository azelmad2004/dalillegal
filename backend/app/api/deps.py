from typing import Optional
from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import extract_bearer_token
from app.database.connection import get_db
from app.models.user import Profile
from app.services.auth_service import auth_service


async def get_current_user(
    authorization: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
) -> Profile:
    token = extract_bearer_token(authorization)
    supa_user = await auth_service.verify_access_token(token)
    supa_id = supa_user.get("id")
    if not supa_id:
        raise UnauthorizedException("Invalid user session.")

    meta = supa_user.get("user_metadata") or {}
    profile = auth_service.get_or_create_profile_from_claims(
        db=db,
        supabase_user_id=supa_id,
        email=supa_user.get("email"),
        full_name=meta.get("full_name", ""),
    )
    if not profile.is_active:
        raise ForbiddenException("User account is disabled.")
    return profile


def require_admin(current_user: Profile = Depends(get_current_user)) -> Profile:
    if current_user.role != "admin":
        raise ForbiddenException("Administrator privileges required.")
    return current_user
