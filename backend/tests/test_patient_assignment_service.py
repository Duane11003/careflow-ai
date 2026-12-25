
from app.models.patient_assignment import PatientAssignment
from app.services.patient_assignment_service import (
    is_user_assigned_to_patient,
)
from sqlalchemy.orm import Session


def test_user_assigned_to_patient(db_session: Session):
    assignment = PatientAssignment(
        patient_id=1,
        user_sub="test-user-123",
    )
    db_session.add(assignment)
    db_session.commit()

    result = is_user_assigned_to_patient(
        db_session,
        user_sub="test-user-123",
        patient_id=1,
    )

    assert result is True


def test_user_not_assigned_to_patient(db_session: Session):
    result = is_user_assigned_to_patient(
        db_session,
        user_sub="test-user-123",
        patient_id=1,
    )

    assert result is False


def test_assignment_does_not_grant_access_to_another_patient(
    db_session: Session,
):
    assignment = PatientAssignment(
        patient_id=1,
        user_sub="test-user-123",
    )
    db_session.add(assignment)
    db_session.commit()

    result = is_user_assigned_to_patient(
        db_session,
        user_sub="test-user-123",
        patient_id=2,
    )

    assert result is False


def test_assignment_does_not_grant_access_to_another_user(
    db_session: Session,
):
    assignment = PatientAssignment(
        patient_id=1,
        user_sub="test-user-123",
    )
    db_session.add(assignment)
    db_session.commit()

    result = is_user_assigned_to_patient(
        db_session,
        user_sub="other-user",
        patient_id=1,
    )

    assert result is False
