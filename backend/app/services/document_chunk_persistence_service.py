from app.models.document import Document
from app.models.document_chunk import DocumentChunk as DocumentChunkModel
from app.services.document_chunking_service import DocumentChunk
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session


def save_document_chunks(
    db: Session,
    document_id: int,
    patient_id: int,
    chunks: list[DocumentChunk],
) -> int:
    try:
        document = db.query(Document).filter(Document.id == document_id, Document.patient_id == patient_id).first()
        if document is None:
            raise ValueError("Document not found for this patient")
        for chunk in chunks:
            if chunk["document_id"] != document_id or chunk["patient_id"] != patient_id:
                raise ValueError("Chunk metadata does not match document")
        db.query(DocumentChunkModel).filter(DocumentChunkModel.document_id == document_id).delete(synchronize_session=False)
        for chunk in chunks:
            chunk_model = DocumentChunkModel(**chunk)
            db.add(chunk_model)
        db.commit()
        return len(chunks)
    except SQLAlchemyError:
        db.rollback()
        raise
