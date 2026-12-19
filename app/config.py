"""Application configuration loaded from environment variables."""

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

# Load local .env if present (Vercel injects environment variables directly)
load_dotenv(PROJECT_ROOT / ".env")


class Settings:
    """Runtime settings for Starlight Tarot."""

    def __init__(self) -> None:
        self.app_name: str = os.getenv("APP_NAME", "星語塔羅 Starlight Tarot")
        self.ai_provider: str = os.getenv("AI_PROVIDER", "gemini").strip().lower()
        self.gemini_api_key: str = os.getenv("GEMINI_API_KEY", "").strip()
        self.gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
        self.openai_api_key: str = os.getenv("OPENAI_API_KEY", "").strip()
        self.openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
        self.database_url: str = os.getenv("DATABASE_URL", "").strip()

    @property
    def active_ai_provider(self) -> str:
        """Return which AI provider is actually configured and ready."""
        if self.ai_provider == "gemini" and self.gemini_api_key:
            return "gemini"
        if self.ai_provider == "openai" and self.openai_api_key:
            return "openai"
        if self.gemini_api_key:
            return "gemini"
        if self.openai_api_key:
            return "openai"
        return "builtin"

    @property
    def db_enabled(self) -> bool:
        return bool(self.database_url)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
