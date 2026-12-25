
from collections.abc import Generator
from unittest.mock import patch

import pytest
from app.database import get_db
from app.main import app
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session


@pytest.fixture
def auth_client(
    db_session: Session,
) -> Generator[TestClient, None, None]:
    # Override the database only.
    # Do NOT override get_current_user.
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def test_missing_token_returns_401(auth_client: TestClient):
    response = auth_client.get("/api/patients")

    assert response.status_code == 401
    assert response.json() == {
        "detail": "Missing credentials"
    }


def test_invalid_token_returns_401(auth_client: TestClient):
    with patch(
        "app.auth.dependencies.verify_access_token"
    ) as mock_verify:

        mock_verify.side_effect = HTTPException(
            status_code=401,
            detail="Invalid or expired access token",
        )

        response = auth_client.get(
            "/api/patients",
            headers={
                "Authorization": "Bearer invalid-token"
            },
        )

        assert response.status_code == 401
        assert response.json() == {
            "detail": "Invalid or expired access token"
        }

        mock_verify.assert_called_once_with("invalid-token")


def test_valid_token_returns_200(auth_client: TestClient):
    with patch(
        "app.auth.dependencies.verify_access_token"
    ) as mock_verify:

        mock_verify.return_value = {
            "sub": "test-user-123",
            "token_use": "access",
            "client_id": "test-client",
            "cognito:groups": ["clinician"]
        }

        response = auth_client.get(
            "/api/patients",
            headers={
                "Authorization": "Bearer valid-token"
            },
        )

        assert response.status_code == 200
        assert response.json() == []

        mock_verify.assert_called_once_with("valid-token")
