from functools import lru_cache
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    APP_ENV: str = "development"
    APP_NAME: str = "Dalil Legal API"
    API_V1_PREFIX: str = "/api/v1"

    FRONTEND_URL: str = "https://dalillegal-frontend-two.vercel.app"
    ALLOWED_ORIGINS: str = ""

    DATABASE_URL: str = ""

    SUPABASE_URL: str = ""
    SUPABASE_PUBLISHABLE_KEY: str = ""
    SUPABASE_SECRET_KEY: str = ""

    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_TEMPERATURE: float = 0.2
    GROQ_MAX_TOKENS: int = 1800
    AI_TIMEOUT_SECONDS: float = 30.0

    JWT_SECRET_KEY: str = ""
    JWT_ALGORITHM: str = "HS256"

    MAX_UPLOAD_SIZE_MB: int = Field(default=10, ge=1, le=50)
    RATE_LIMIT_PER_MINUTE: int = Field(default=60, ge=5, le=1000)

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.lower() == "production"

    @property
    def cors_origins(self) -> List[str]:
        origins = [self.FRONTEND_URL.rstrip("/")] if self.FRONTEND_URL else []
        if self.ALLOWED_ORIGINS:
            for item in self.ALLOWED_ORIGINS.split(","):
                cleaned = item.strip().rstrip("/")
                if cleaned and cleaned not in origins:
                    origins.append(cleaned)
        if not self.is_production:
            for local in ("https://dalillegal-frontend-two.vercel.app", "http://127.0.0.1:3000", "http://localhost:5500"):
                if local not in origins:
                    origins.append(local)
        return origins

    def validate_production_settings(self) -> None:
        if not self.is_production:
            return
        missing = []
        if not self.DATABASE_URL:
            missing.append("DATABASE_URL")
        if not self.SUPABASE_URL:
            missing.append("SUPABASE_URL")
        if not self.SUPABASE_PUBLISHABLE_KEY:
            missing.append("SUPABASE_PUBLISHABLE_KEY")
        if not self.SUPABASE_SECRET_KEY:
            missing.append("SUPABASE_SECRET_KEY")
        if missing:
            raise RuntimeError(
                f"Missing required production environment variables: {', '.join(missing)}"
            )


@lru_cache
def get_settings() -> Settings:
    return Settings()
