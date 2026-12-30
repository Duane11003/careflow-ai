from typing import Annotated  # noqa: I001

from app.auth.dependencies import get_current_user, require_permission
from app.auth.patient_access import require_patient_access
from app.database import get_db
from app.services.document_storage_service import save_document
from app.services.document_validation_service import validate_document
from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.services.document_service import create_document
from pathlib import Path
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.post('/api/patients/{patient_id}/documents', status_code=201, dependencies=[Depends(require_permission("documents:upload")), Depends(require_patient_access)])
def upload_document(patient_id: int, file: UploadFile, db: Annotated[Session, Depends(get_db)]):
    storage_path: str | None = None
    try:
        filename = validate_document(file)
        storage_path = save_document(file)
        created_document = create_document(db=db, patient_id=patient_id, storage_path=storage_path, filename=filename)
        return {"id": created_document.id, "patient_id": created_document.patient_id, "filename": created_document.filename, "status": created_document.status.value}

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except SQLAlchemyError as exc:
        db.rollback()
        if storage_path is not None:
            Path(storage_path).unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to save document",
        ) from exc
