import pytest
from fastapi.testclient import TestClient

from app.auth.dependencies import get_current_user
from app.main import app


@pytest.mark.parametrize(
    "groups, endpoint, expected_status",
    [
        (["clinician"], "/api/patients", 200),
        (["pharmacist"], "/api/patients", 403),
        (["admin"], "/api/patients", 403),
        (["care_coordinator"], "/api/patients", 200),
        (["pharmacist"], "/api/patients/1/medications", 200),
        (["pharmacist"], "/api/patients/1/appointments", 403),
    ],
)
def test_patient_role_permissions(
    client: TestClient,
    groups: list[str],
    endpoint: str,
    expected_status: int,
):
    app.dependency_overrides[get_current_user] = lambda: {
        "sub": "test-user-123",
        "cognito:groups": groups,
    }

    response = client.get(endpoint)

    assert response.status_code == expected_status