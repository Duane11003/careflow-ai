
from fastapi.testclient import TestClient
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models.patient_assignment import PatientAssignment


def remove_assignments(
    db_session: Session,
    patient_ids: list[int] | None = None,
) -> None:
    statement = delete(PatientAssignment).where(
        PatientAssignment.user_sub == "test-user-123"
    )

    if patient_ids is not None:
        statement = statement.where(
            PatientAssignment.patient_id.in_(patient_ids)
        )

    db_session.execute(statement)
    db_session.commit()


def test_directory_returns_only_assigned_patients(
    client: TestClient,
    db_session: Session,
):
    # Keep Patient 1 assigned; remove assignments for 2 and 3.
    remove_assignments(db_session, [2, 3])

    response = client.get("/api/patients")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == 1


def test_unassigned_patient_returns_403(
    client: TestClient,
    db_session: Session,
):
    remove_assignments(db_session, [2])

    response = client.get("/api/patients/2")

    assert response.status_code == 403
    assert response.json() == {
        "detail": "Not assigned to this patient"
    }


def test_assigned_patient_returns_200(
    client: TestClient,
):
    response = client.get("/api/patients/1")

    assert response.status_code == 200
    assert response.json()["id"] == 1


def test_directory_returns_empty_when_no_assignments(
    client: TestClient,
    db_session: Session,
):
    remove_assignments(db_session)

    response = client.get("/api/patients")

    assert response.status_code == 200
    assert response.json() == []


def test_unassigned_patient_related_records_return_403(
    client: TestClient,
    db_session: Session,
):
    remove_assignments(db_session, [1])

    endpoints = [
        "/api/patients/1/medications",
        "/api/patients/1/appointments",
        "/api/patients/1/discharge-records",
    ]

    for endpoint in endpoints:
        response = client.get(endpoint)

        assert response.status_code == 403
        assert response.json() == {
            "detail": "Not assigned to this patient"
        }
