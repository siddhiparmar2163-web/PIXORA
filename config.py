"""Application configuration loaded cleanly from environment variables."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Centralized typed settings for PIXORA."""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "PIXORA"
    APP_ENV: str = "development"
    DEBUG: bool = True
    HOST: str = "127.0.0.1"
    PORT: int = 8000

    # Security
    SECRET_KEY: str = "pixora-dev-secret-change-in-production-9f8e7d6c5b4a3210"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # CORS
    ALLOWED_ORIGINS: str = (
        "http://127.0.0.1:8000,http://localhost:8000,"
        "http://127.0.0.1:5500,http://localhost:5500,"
        "http://127.0.0.1:3000,http://localhost:3000,"
        "http://127.0.0.1:8080,http://localhost:8080,"
        "http://127.0.0.1:5173,http://localhost:5173"
    )

    # Database
    DATABASE_URL: str = f"sqlite:///{(BASE_DIR / 'pixora.db').as_posix()}"

    # File Storage
    MAX_UPLOAD_SIZE_MB: int = 5
    UPLOAD_DIR: str = "uploads"
    GENERATED_DIR: str = "generated"

    # Rate Limiting
    AI_RATE_LIMIT_PER_MINUTE: int = 10
    AI_DAILY_QUOTA_PER_USER: int = 40
    AUTH_RATE_LIMIT_PER_MINUTE: int = 15
    GALLERY_RATE_LIMIT_PER_MINUTE: int = 20

    # AI Providers
    AI_PROVIDER: str = "auto"  # auto | gemini | openai | demo
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_IMAGE_MODEL: str = "dall-e-3"
    ENABLE_IMAGE_GENERATION: bool = False

    # Payments (Razorpay Test Mode)
    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_KEY_SECRET: str = ""
    RAZORPAY_WEBHOOK_SECRET: str = ""
    PRO_PASS_PRICE_INR: int = 999

    # Admin & Hosting
    ADMIN_BOOTSTRAP_EMAIL: str = ""
    ADMIN_BOOTSTRAP_PASSWORD: str = ""
    APP_BASE_URL: str = "http://127.0.0.1:8000"

    # Google OAuth 2.0 (Optional — leave blank if unconfigured)
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = "http://127.0.0.1:8000/api/auth/google/callback"

    # Licensed Stock Media APIs (Optional)
    PEXELS_API_KEY: str = ""
    UNSPLASH_ACCESS_KEY: str = ""
    PIXABAY_API_KEY: str = ""

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]

    @property
    def upload_path(self) -> Path:
        p = Path(self.UPLOAD_DIR)
        if not p.is_absolute():
            p = BASE_DIR / p
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def generated_path(self) -> Path:
        p = Path(self.GENERATED_DIR)
        if not p.is_absolute():
            p = BASE_DIR / p
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def max_upload_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    def resolved_ai_provider(self) -> str:
        """Determine active AI provider honestly without faking live AI."""
        mode = (self.AI_PROVIDER or "auto").strip().lower()
        if mode == "demo":
            return "demo"
        if mode == "gemini":
            return "gemini" if self.GEMINI_API_KEY.strip() else "demo"
        if mode == "openai":
            return "openai" if self.OPENAI_API_KEY.strip() else "demo"
        # auto
        if self.GEMINI_API_KEY.strip():
            return "gemini"
        if self.OPENAI_API_KEY.strip():
            return "openai"
        return "demo"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
