"""
Firebase Admin SDK initialisation — singleton pattern.
Idempotent: safe to call multiple times.
"""
import os
import logging

import firebase_admin
from firebase_admin import credentials, firestore, storage

from app.config import settings

logger = logging.getLogger(__name__)

_firestore_client = None
_storage_bucket = None


def init_firebase() -> None:
    """Initialise Firebase Admin SDK exactly once."""
    if firebase_admin._apps:
        return  # already initialised

    creds_path = settings.GOOGLE_APPLICATION_CREDENTIALS
    if creds_path and os.path.exists(creds_path):
        # Local dev: use service-account JSON
        cred = credentials.Certificate(creds_path)
        logger.info("Firebase: using service-account credentials from %s", creds_path)
    else:
        # Cloud Run: use Application Default Credentials
        cred = credentials.ApplicationDefault()
        logger.info("Firebase: using Application Default Credentials (Cloud Run)")

    firebase_admin.initialize_app(cred, {
        "storageBucket": settings.FIREBASE_STORAGE_BUCKET,
    })
    logger.info("Firebase Admin SDK initialised for project %s", settings.GCP_PROJECT_ID)


def db():
    """Return a Firestore client singleton."""
    global _firestore_client
    if _firestore_client is None:
        _firestore_client = firestore.client()
    return _firestore_client


def bucket():
    """Return the default Firebase Storage bucket."""
    global _storage_bucket
    if _storage_bucket is None:
        _storage_bucket = storage.bucket()
    return _storage_bucket
