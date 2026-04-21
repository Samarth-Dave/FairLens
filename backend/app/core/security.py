"""
Firebase JWT verification for FastAPI requests.
"""
import logging

from fastapi import HTTPException
from firebase_admin import auth

logger = logging.getLogger(__name__)


def verify_token(id_token: str) -> dict:
    """
    Verify a Firebase ID token.

    Returns decoded claims dict with at least ``uid`` and ``email``.
    Raises HTTPException(401) if the token is invalid or expired.
    """
    try:
        decoded = auth.verify_id_token(id_token, clock_skew_seconds=10)
        return {
            "uid": decoded["uid"],
            "email": decoded.get("email", ""),
            "name": decoded.get("name", ""),
        }
    except auth.ExpiredIdTokenError:
        logger.warning("Expired Firebase token received")
        raise HTTPException(status_code=401, detail="Token has expired")
    except auth.InvalidIdTokenError as exc:
        logger.warning("Invalid Firebase token: %s", exc)
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception as exc:
        logger.error("Token verification error: %s", exc)
        raise HTTPException(status_code=401, detail="Authentication failed")
