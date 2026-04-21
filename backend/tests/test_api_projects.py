"""
Integration-level tests for the projects API route.
Uses httpx TestClient — no real Firebase required via mock.
"""
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """FastAPI test client with Firebase mocked out."""
    with patch("app.core.firebase.init_firebase"), \
         patch("app.core.firebase.db") as mock_db, \
         patch("app.core.security.verify_token") as mock_verify:

        mock_verify.return_value = {"uid": "test_uid_001", "email": "test@example.com"}

        # Mock Firestore
        mock_collection = MagicMock()
        mock_db.return_value.collection.return_value = mock_collection

        from app.main import app
        yield TestClient(app)


def test_health_endpoint(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data


def test_create_project_requires_auth():
    """Without auth header → 422 (missing required header)."""
    with patch("app.core.firebase.init_firebase"):
        from app.main import app
        c = TestClient(app)
        response = c.post("/api/v1/projects", json={"name": "Test", "domain": "hiring"})
        # Should get 422 (missing Authorization header) or 401
        assert response.status_code in (422, 401)


def test_create_project_with_auth(client):
    """With valid auth, create project should return 201."""
    with patch("app.services.firestore_repo.create_project") as mock_create:
        from datetime import datetime
        mock_create.return_value = {
            "id": "proj_001",
            "ownerId": "test_uid_001",
            "name": "Test Project",
            "domain": "hiring",
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
        }
        response = client.post(
            "/api/v1/projects",
            json={"name": "Test Project", "domain": "hiring"},
            headers={"Authorization": "Bearer fake_token"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Project"
