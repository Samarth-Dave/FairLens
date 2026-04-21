"""
FastAPI dependency providers — reusable Depends() factories.
"""
from fastapi import Depends, Header, HTTPException

from app.core.firebase import db as _db, bucket as _bucket
from app.core.gemini import GeminiClient
from app.core.security import verify_token


# ── Auth ──────────────────────────────────────────────────────────────────────
async def get_current_user(authorization: str = Header(...)) -> dict:
    """Verify Firebase ID token and return decoded claims."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header format")
    token = authorization.removeprefix("Bearer ").strip()
    return verify_token(token)


# ── Singletons ────────────────────────────────────────────────────────────────
def get_firestore():
    return _db()


def get_storage():
    return _bucket()


_gemini_client: GeminiClient | None = None


def get_gemini() -> GeminiClient:
    global _gemini_client
    if _gemini_client is None:
        _gemini_client = GeminiClient()
    return _gemini_client
