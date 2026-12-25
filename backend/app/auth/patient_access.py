from typing import Annotated

from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database import get_db
from app.services.patient_assignment_service import (
    is_user_assigned_to_patient,
)


def require_patient_access(
    patient_id: int,
    user: Annotated[dict, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    sub = user.get("sub")
    if not sub:
        raise HTTPException(status_code=401, detail="Invalid user identity")
    if not is_user_assigned_to_patient(db=db, user_sub=sub, patient_id=patient_id):
        raise HTTPException(status_code=403, detail="Not assigned to this patient")
