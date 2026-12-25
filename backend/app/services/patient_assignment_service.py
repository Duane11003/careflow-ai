from app.models.patient_assignment import PatientAssignment
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.patient import Patient



def is_user_assigned_to_patient(
    db: Session,
    user_sub: str,
    patient_id: int,
) -> bool:

    statement = select(PatientAssignment).where(PatientAssignment.patient_id == patient_id, PatientAssignment.user_sub == user_sub)
    result = db.scalar(statement)
    return result is not None

def get_patients_assigned_to_user(
    db: Session,
    user_sub: str,
) -> list[Patient]:

    statement = (
        select(Patient)
        .join(PatientAssignment, Patient.id == PatientAssignment.patient_id)
        .where(PatientAssignment.user_sub == user_sub)
    )

    return list(db.scalars(statement).all())