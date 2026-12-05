from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DischargeRecord(BaseModel):
    id: int
    patient_id: int
    diagnosis: str
    discharge_summary: str
    discharge_instructions: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)