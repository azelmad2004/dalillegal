from typing import Any, Dict, Optional
import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import ServiceUnavailableException, UnauthorizedException
from app.models.user import Profile


class AuthService:
    def _headers(self, use_service_role: bool = False) -> Dict[str, str]:
        settings = get_settings()
        key = settings.SUPABASE_SECRET_KEY if use_service_role else settings.SUPABASE_PUBLISHABLE_KEY
        if not settings.SUPABASE_URL or not key:
            raise ServiceUnavailableException(
                "Supabase Auth is not configured. Set SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY."
            )
        return {
            "apikey": key,
            "Content-Type": "application/json",
        }

    async def register_user(
        self,
        db: Session,
        email: str,
        password: str,
        full_name: str,
        preferred_language: str = "fr",
    ) -> Dict[str, Any]:
        settings = get_settings()
        url = f"{settings.SUPABASE_URL.rstrip('/')}/auth/v1/signup"
        payload = {
            "email": email,
            "password": password,
            "data": {"full_name": full_name, "preferred_language": preferred_language},
        }
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(url, json=payload, headers=self._headers())
        except httpx.HTTPError as exc:
            raise ServiceUnavailableException("Unable to reach Supabase Auth.") from exc

        data = resp.json()
        if resp.status_code >= 400:
            raise UnauthorizedException(data.get("msg") or data.get("error_description") or "Registration failed.")

        user_data = data.get("user") or {}
        supa_id = user_data.get("id")
        if not supa_id:
            raise UnauthorizedException("Supabase did not return a user ID.")

        profile = db.query(Profile).filter(Profile.supabase_user_id == supa_id).first()
        if not profile:
            profile = Profile(
                supabase_user_id=supa_id,
                email=email.lower().strip(),
                full_name=full_name.strip(),
                preferred_language=preferred_language,
                role="user",
            )
            db.add(profile)
            db.commit()
            db.refresh(profile)

        return {
            "access_token": data.get("access_token") or "",
            "refresh_token": data.get("refresh_token"),
            "expires_in": data.get("expires_in"),
            "user_id": str(profile.id),
            "email": profile.email,
            "full_name": profile.full_name,
            "role": profile.role,
        }

    async def login_user(self, db: Session, email: str, password: str) -> Dict[str, Any]:
        settings = get_settings()
        url = f"{settings.SUPABASE_URL.rstrip('/')}/auth/v1/token?grant_type=password"
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(
                    url,
                    json={"email": email, "password": password},
                    headers=self._headers(),
                )
        except httpx.HTTPError as exc:
            raise ServiceUnavailableException("Unable to reach Supabase Auth.") from exc

        data = resp.json()
        if resp.status_code >= 400:
            raise UnauthorizedException(data.get("error_description") or data.get("msg") or "Invalid credentials.")

        user_data = data.get("user") or {}
        supa_id = user_data.get("id")
        if not supa_id:
            raise UnauthorizedException("Invalid authentication response.")

        profile = db.query(Profile).filter(Profile.supabase_user_id == supa_id).first()
        if not profile:
            meta = user_data.get("user_metadata") or {}
            profile = Profile(
                supabase_user_id=supa_id,
                email=(user_data.get("email") or email).lower().strip(),
                full_name=meta.get("full_name", ""),
                preferred_language=meta.get("preferred_language", "fr"),
                role="user",
            )
            db.add(profile)
            db.commit()
            db.refresh(profile)

        return {
            "access_token": data.get("access_token") or "",
            "refresh_token": data.get("refresh_token"),
            "expires_in": data.get("expires_in"),
            "user_id": str(profile.id),
            "email": profile.email,
            "full_name": profile.full_name,
            "role": profile.role,
        }

    async def verify_access_token(self, token: str) -> Dict[str, Any]:
        settings = get_settings()
        if not settings.SUPABASE_URL or not settings.SUPABASE_PUBLISHABLE_KEY:
            raise ServiceUnavailableException("Supabase Auth is not configured.")
        url = f"{settings.SUPABASE_URL.rstrip('/')}/auth/v1/user"
        headers = {
            "apikey": settings.SUPABASE_PUBLISHABLE_KEY,
            "Authorization": f"Bearer {token}",
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(url, headers=headers)
        except httpx.HTTPError as exc:
            raise ServiceUnavailableException("Unable to verify session with Supabase Auth.") from exc

        if resp.status_code != 200:
            raise UnauthorizedException("Invalid or expired access token.")
        return resp.json()

    async def logout_user(self, token: str) -> None:
        settings = get_settings()
        if not settings.SUPABASE_URL or not settings.SUPABASE_PUBLISHABLE_KEY:
            return
        url = f"{settings.SUPABASE_URL.rstrip('/')}/auth/v1/logout"
        headers = {
            "apikey": settings.SUPABASE_PUBLISHABLE_KEY,
            "Authorization": f"Bearer {token}",
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                await client.post(url, headers=headers)
        except httpx.HTTPError:
            pass

    def get_or_create_profile_from_claims(
        self,
        db: Session,
        supabase_user_id: str,
        email: Optional[str] = None,
        full_name: str = "",
    ) -> Profile:
        profile = db.query(Profile).filter(Profile.supabase_user_id == supabase_user_id).first()
        if profile:
            return profile
        profile = Profile(
            supabase_user_id=supabase_user_id,
            email=(email or f"{supabase_user_id}@users.dalillegal.ma").lower(),
            full_name=full_name,
            role="user",
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)
        return profile


auth_service = AuthService()
