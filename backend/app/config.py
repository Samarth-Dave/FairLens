"""
FairLens settings — single source of truth for all env vars.
Uses pydantic-settings v2; reads from .env file automatically.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Environment
    ENV: str = "dev"

    # GCP / Firebase
    GCP_PROJECT_ID: str = "fairlens-dev"
    FIREBASE_STORAGE_BUCKET: str = "fairlens-dev.appspot.com"
    GOOGLE_APPLICATION_CREDENTIALS: str = ""

    # Gemini
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-pro-latest"

    # CORS
    FRONTEND_ORIGIN: str = "http://localhost:5173"

    # Upload limits
    MAX_UPLOAD_MB: int = 50


settings = Settings()
