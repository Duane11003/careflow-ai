from typing import Annotated

from app.auth.dependencies import get_current_user, require_permission
from app.auth.patient_access import require_patient_access
from app.database import get_db
from app.schemas.appointment import Appointment as AppointmentSchema
from app.schemas.discharge_record import DischargeRecord as DischargeRecordSchema
from app.schemas.medication import Medication as MedicationSchema
from app.schemas.patient import Patient
from app.services.appointment_service import get_appointments_by_patient_id
from app.services.discharge_record_service import get_discharge_records_by_patient_id
from app.services.medication_service import get_medications_by_patient_id
from app.services.patient_assignment_service import get_patients_assigned_to_user
from app.services.patient_service import get_patient_by_id
from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.services.document_storage_service import save_document
from app.services.document_validation_service import validate_document

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get("/api/patients",response_model=list[Patient],dependencies=[Depends(require_permission("patients:read"))])
def get_patients(db: Annotated[Session, Depends(get_db)],user: Annotated[dict, Depends(get_current_user)]):
    user_sub = user.get("sub")

    if not user_sub:
        raise HTTPException(status_code=401, detail="Invalid user identity")

    return get_patients_assigned_to_user(db, user_sub)


@router.get('/api/patients/{patient_id}', response_model=Patient, dependencies=[Depends(require_permission("patients:read")), Depends(require_patient_access)])
def get_patient(patient_id: int, db: Annotated[Session, Depends(get_db)]):
    patient = get_patient_by_id(db, patient_id)
    
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    return patient

@router.get('/api/patients/{patient_id}/medications', response_model=list[MedicationSchema], dependencies=[Depends(require_permission("medications:read")), Depends(require_patient_access)])
def get_patient_medications(patient_id: int, db: Annotated[Session, Depends(get_db)]):
    patient = get_patient_by_id(db, patient_id)
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    return get_medications_by_patient_id(db, patient_id)

@router.get('/api/patients/{patient_id}/appointments', response_model=list[AppointmentSchema], dependencies=[Depends(require_permission("appointments:read")), Depends(require_patient_access)])
def get_patient_appointments(patient_id: int, db: Annotated[Session, Depends(get_db)]):
    patient = get_patient_by_id(db, patient_id)
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    return get_appointments_by_patient_id(db, patient_id)


@router.get('/api/patients/{patient_id}/discharge-records', response_model=list[DischargeRecordSchema], dependencies=[Depends(require_permission("discharges:read")), Depends(require_patient_access)])
def get_patient_discharge_records(patient_id: int, db: Annotated[Session, Depends(get_db)]):
    patient = get_patient_by_id(db, patient_id)
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    return get_discharge_records_by_patient_id(db, patient_id)


