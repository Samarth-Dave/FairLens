"""
Firebase Storage upload / download helpers.
"""
import logging
import tempfile
from datetime import timedelta
from pathlib import Path

from google.cloud import storage as gcs

from app.core.firebase import bucket as get_bucket

logger = logging.getLogger(__name__)


def upload_file(local_path: str, gcs_path: str, content_type: str) -> str:
    """
    Upload a local file to Firebase Storage.
    Returns the full gs:// URI.
    """
    b = get_bucket()
    blob = b.blob(gcs_path)
    blob.upload_from_filename(local_path, content_type=content_type)
    logger.info("Uploaded %s → gs://%s/%s", local_path, b.name, gcs_path)
    return f"gs://{b.name}/{gcs_path}"


def upload_bytes(data: bytes, gcs_path: str, content_type: str) -> str:
    """Upload raw bytes to Firebase Storage. Returns gs:// URI."""
    b = get_bucket()
    blob = b.blob(gcs_path)
    blob.upload_from_string(data, content_type=content_type)
    logger.info("Uploaded bytes (%d) → gs://%s/%s", len(data), b.name, gcs_path)
    return f"gs://{b.name}/{gcs_path}"


def download_to_tmpfile(gcs_path: str) -> Path:
    """
    Download a GCS object to a temporary file.
    Returns the Path to the temp file — caller is responsible for cleanup.
    """
    b = get_bucket()
    blob = b.blob(gcs_path)
    suffix = Path(gcs_path).suffix or ".tmp"
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    blob.download_to_filename(tmp.name)
    logger.info("Downloaded gs://%s/%s → %s", b.name, gcs_path, tmp.name)
    return Path(tmp.name)


def signed_url(gcs_path: str, expires_in_minutes: int = 15) -> str:
    """Generate a signed URL for temporary public download access."""
    b = get_bucket()
    blob = b.blob(gcs_path)
    url = blob.generate_signed_url(
        expiration=timedelta(minutes=expires_in_minutes),
        method="GET",
        version="v4",
    )
    return url
