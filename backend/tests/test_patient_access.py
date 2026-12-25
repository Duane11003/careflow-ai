
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.patient_access import require_patient_access
from app.database import get_db
from app.models.patient_assignment import PatientAssignment


@pytest.fixture
def access_app(db_session: Session):
    test_app = FastAPI()

    @test_app.get(
        "/patients/{patient_id}",
        dependencies=[Depends(require_patient_access)],
    )
    def protected_patient(patient_id: int):
        return {"patient_id": patient_id}

    def override_get_db():
        yield db_session

    test_app.dependency_overrides[get_db] = override_get_db

    return test_app


def set_user(test_app: FastAPI, sub: str | None):
    test_app.dependency_overrides[get_current_user] = lambda: {
        "sub": sub,
        "cognito:groups": ["clinician"],
    }


def test_assigned_user_can_access_patient(access_app, db_session):
    db_session.add(
        PatientAssignment(
            patient_id=1,
            user_sub="test-user-123",
        )
    )
    db_session.commit()

    set_user(access_app, "test-user-123")

    with TestClient(access_app) as client:
        response = client.get("/patients/1")

    assert response.status_code == 200


def test_unassigned_user_cannot_access_patient(access_app):
    set_user(access_app, "test-user-123")

    with TestClient(access_app) as client:
        response = client.get("/patients/1")

    assert response.status_code == 403
    assert response.json() == {
        "detail": "Not assigned to this patient"
    }


def test_user_cannot_access_another_patient(access_app, db_session):
    db_session.add(
        PatientAssignment(
            patient_id=1,
            user_sub="test-user-123",
        )
    )
    db_session.commit()

    set_user(access_app, "test-user-123")

    with TestClient(access_app) as client:
        response = client.get("/patients/2")

    assert response.status_code == 403


def test_missing_sub_returns_401(access_app):
    set_user(access_app, None)

    with TestClient(access_app) as client:
        response = client.get("/patients/1")

    assert response.status_code == 401
    assert response.json() == {
        "detail": "Invalid user identity"
    }
