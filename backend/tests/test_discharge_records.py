
from fastapi.testclient import TestClient


def test_get_discharge_records_success(client: TestClient):
    response = client.get("/api/patients/1/discharge-records")
    data = response.json()

    assert response.status_code == 200
    assert len(data) == 1
    assert data[0]["patient_id"] == 1
    assert data[0]["diagnosis"] == "Hypertension"
    assert data[0]["created_at"] is not None


def test_get_discharge_records_empty(client: TestClient):
    response = client.get("/api/patients/2/discharge-records")

    assert response.status_code == 200
    assert response.json() == []


def test_get_discharge_records_not_found(client: TestClient):
    response = client.get("/api/patients/999/discharge-records")

    assert response.status_code == 403
    assert response.json() == {"detail": "Not assigned to this patient"}
