from app.models.discharge_record import DischargeRecord
from sqlalchemy import select
from sqlalchemy.orm import Session


def get_discharge_records_by_patient_id(db: Session, patient_id: int) -> list[DischargeRecord]:
    statement = select(DischargeRecord).where(DischargeRecord.patient_id == patient_id)
    records = db.scalars(statement).all()
    return list(records)
    