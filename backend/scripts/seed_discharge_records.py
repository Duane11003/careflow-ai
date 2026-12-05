
from typing import TypedDict

from sqlalchemy import select

from app.database import SessionLocal
from app.models.patient import Patient
from app.models.medication import Medication
from app.models.appointment import Appointment
from app.models.discharge_record import DischargeRecord


class DischargeRecordSeed(TypedDict):
    patient: tuple[str, str]
    diagnosis: str
    discharge_summary: str
    discharge_instructions: str


def seed_discharge_records() -> None:
    records: list[DischargeRecordSeed] = [
        {
            "patient": ("John", "Smith"),
            "diagnosis": "Hypertension",
            "discharge_summary": (
                "Patient was admitted for elevated blood pressure "
                "and stabilized with medication."
            ),
            "discharge_instructions": (
                "Take prescribed medication daily, monitor blood "
                "pressure at home, and attend follow-up appointments."
            ),
        },
        {
            "patient": ("Jane", "Smith"),
            "diagnosis": "Hyperlipidemia",
            "discharge_summary": (
                "Patient was treated for elevated cholesterol levels "
                "and discharged in stable condition."
            ),
            "discharge_instructions": (
                "Continue prescribed cholesterol medication, "
                "maintain a heart-healthy diet, and follow up "
                "with the primary care provider."
            ),
        },
        {
            "patient": ("Adam", "Smith"),
            "diagnosis": "Hypertension",
            "discharge_summary": (
                "Patient was evaluated for hypertension and "
                "discharged after medication adjustment."
            ),
            "discharge_instructions": (
                "Take prescribed medication, record daily blood "
                "pressure readings, and attend the medication "
                "review appointment."
            ),
        },
    ]

    with SessionLocal() as db:
        for item in records:
            first_name, last_name = item["patient"]

            patient = db.scalars(
                select(Patient).where(
                    Patient.first_name == first_name,
                    Patient.last_name == last_name,
                )
            ).first()

            if patient is None:
                print(f"Patient not found: {first_name} {last_name}")
                continue

            existing_record = db.scalars(
                select(DischargeRecord).where(
                    DischargeRecord.patient_id == patient.id,
                    DischargeRecord.diagnosis == item["diagnosis"],
                    DischargeRecord.discharge_summary == item["discharge_summary"],
                )
            ).first()

            if existing_record is not None:
                print(f"Discharge record already exists for {first_name} {last_name}")
                continue

            record = DischargeRecord(
                patient_id=patient.id,
                diagnosis=item["diagnosis"],
                discharge_summary=item["discharge_summary"],
                discharge_instructions=item["discharge_instructions"],
            )

            db.add(record)
            print(f"Added discharge record for {first_name} {last_name}")

        db.commit()

    print("Discharge record seeding complete.")


if __name__ == "__main__":
    seed_discharge_records()
