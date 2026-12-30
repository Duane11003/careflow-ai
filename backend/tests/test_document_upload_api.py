
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from app.auth.dependencies import get_current_user
from app.main import app
from app.services.document_storage_service import save_document


@pytest.fixture
def upload_storage(tmp_path: Path, monkeypatch):
    def save_to_temp(file):
        return save_document(file, storage_dir=tmp_path)

    monkeypatch.setattr(
        "app.routers.documents.save_document",
        save_to_temp,
    )

    return tmp_path


def make_pdf(content: bytes = b"%PDF-1.7 test PDF content"):
    return {
        "file": (
            "discharge-summary.pdf",
            BytesIO(content),
            "application/pdf",
        )
    }


def test_successful_document_upload(
    client: TestClient,
    upload_storage: Path,
):
    response = client.post(
        "/api/patients/1/documents",
        files=make_pdf(),
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["patient_id"] == 1
    assert data["filename"] == "discharge-summary.pdf"
    assert data["status"] == "pending"

    saved_files = list(upload_storage.iterdir())

    assert len(saved_files) == 1
    assert saved_files[0].read_bytes() == b"%PDF-1.7 test PDF content"


def test_invalid_pdf_returns_400(
    client: TestClient,
    upload_storage: Path,
):
    response = client.post(
        "/api/patients/1/documents",
        files=make_pdf(b"This is not a PDF"),
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid PDF"

    assert list(upload_storage.iterdir()) == []


def test_empty_file_returns_400(
    client: TestClient,
    upload_storage: Path,
):
    response = client.post(
        "/api/patients/1/documents",
        files=make_pdf(b""),
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "File is empty"

    assert list(upload_storage.iterdir()) == []


def test_user_without_upload_permission_returns_403(
    client: TestClient,
    upload_storage: Path,
):
    app.dependency_overrides[get_current_user] = lambda: {
        "sub": "test-user-123",
        "cognito:groups": ["pharmacist"],
    }

    response = client.post(
        "/api/patients/1/documents",
        files=make_pdf(),
    )

    assert response.status_code == 403
    assert list(upload_storage.iterdir()) == []


def test_unassigned_user_returns_403(
    client: TestClient,
    upload_storage: Path,
):
    app.dependency_overrides[get_current_user] = lambda: {
        "sub": "unassigned-user",
        "cognito:groups": ["clinician"],
    }

    response = client.post(
        "/api/patients/1/documents",
        files=make_pdf(),
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "Not assigned to this patient"
    )

    assert list(upload_storage.iterdir()) == []


def test_database_failure_removes_saved_file(
    client: TestClient,
    upload_storage: Path,
):
    with patch(
        "app.routers.documents.create_document",
        side_effect=SQLAlchemyError("Database unavailable"),
    ):
        response = client.post(
            "/api/patients/1/documents",
            files=make_pdf(),
        )

    assert response.status_code == 500
    assert response.json() == {
        "detail": "Failed to save document"
    }

    assert list(upload_storage.iterdir()) == []
