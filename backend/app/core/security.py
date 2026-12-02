from typing import Any, Dict, Optional
import jwt
from jwt import InvalidTokenError

from app.core.config import get_settings
from app.core.exceptions import UnauthorizedException


def decode_jwt_token(token: str) -> Dict[str, Any]:
    """
    Decode and verify a JWT token using configured JWT_SECRET_KEY when available.
    Supabase tokens should primarily be verified via Supabase Auth (/auth/v1/user)
    or Supabase JWKS / JWT secret.
    """
    settings = get_settings()
    if not token:
        raise UnauthorizedException("Missing bearer token.")

    if settings.JWT_SECRET_KEY:
        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM],
                options={"verify_aud": False},
            )
            return payload
        except InvalidTokenError as exc:
            raise UnauthorizedException("Invalid or expired access token.") from exc

    raise UnauthorizedException("Token verification key is not configured.")


def extract_bearer_token(authorization: Optional[str]) -> str:
    if not authorization:
        raise UnauthorizedException("Missing Authorization header.")
    parts = authorization.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise UnauthorizedException("Invalid Authorization header format. Expected 'Bearer <token>'.")
    return parts[1].strip()
