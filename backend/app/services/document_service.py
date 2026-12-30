from sqlalchemy.orm import Session

from app.models.document import Document

def create_document(db: Session, patient_id: int, filename: str, storage_path: str) -> Document:
    document = Document(filename=filename, patient_id=patient_id, storage_path=storage_path)
    db.add(document)
    db.commit()
    db.refresh(document)
    return document