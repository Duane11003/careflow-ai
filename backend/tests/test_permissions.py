
import pytest
from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.auth.dependencies import get_current_user, require_permission


@pytest.fixture
def app():
    test_app = FastAPI()

    @test_app.get("/test-permission")
    def protected_route(
        user: dict = Depends(require_permission("patients:read")),
    ):
        return {"sub": user["sub"]}

    return test_app


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def set_user(app, groups):
    app.dependency_overrides[get_current_user] = lambda: {
        "sub": "test-user-123",
        "cognito:groups": groups,
    }


def test_clinician_has_permission(app, client):
    set_user(app, ["clinician"])

    response = client.get("/test-permission")

    assert response.status_code == 200
    assert response.json() == {"sub": "test-user-123"}


def test_care_coordinator_has_permission(app, client):
    set_user(app, ["care_coordinator"])

    response = client.get("/test-permission")

    assert response.status_code == 200


def test_pharmacist_denied_without_permission(app, client):
    set_user(app, ["pharmacist"])

    response = client.get("/test-permission")

    assert response.status_code == 403
    assert response.json() == {"detail": "Not authorized"}


def test_admin_denied_clinical_access(app, client):
    set_user(app, ["admin"])

    response = client.get("/test-permission")

    assert response.status_code == 403


def test_unknown_group_denied(app, client):
    set_user(app, ["unknown_role"])

    response = client.get("/test-permission")

    assert response.status_code == 403


def test_no_groups_denied(app, client):
    set_user(app, [])

    response = client.get("/test-permission")

    assert response.status_code == 403


def test_missing_groups_claim_denied(app, client):
    app.dependency_overrides[get_current_user] = lambda: {
        "sub": "test-user-123",
    }

    response = client.get("/test-permission")

    assert response.status_code == 403


def test_multiple_groups_grants_permission(app, client):
    set_user(app, ["pharmacist", "clinician"])

    response = client.get("/test-permission")

    assert response.status_code == 200


def test_clinician_can_update_patients():
    test_app = FastAPI()

    @test_app.get(
        "/test-update",
        dependencies=[Depends(require_permission("patients:update"))],
    )
    def protected_route():
        return {"success": True}

    test_app.dependency_overrides[get_current_user] = lambda: {
        "sub": "test-user-123",
        "cognito:groups": ["clinician"],
    }

    with TestClient(test_app) as client:
        response = client.get("/test-update")

    assert response.status_code == 200
    assert response.json() == {"success": True}
