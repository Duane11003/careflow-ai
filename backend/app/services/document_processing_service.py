import logging

from app.database import SessionLocal
from app.models.document import Document, Status
from app.services.document_chunk_persistence_service import save_document_chunks
from app.services.document_chunking_service import chunk_document
from app.services.document_extraction_service import extract_document_text

logger = logging.getLogger(__name__)


def process_document(document_id: int) -> None:
    with SessionLocal() as db:
        document = db.get(Document, document_id)

        if document is None:
            raise ValueError(f"Document {document_id} is not found")

        if document.status != Status.PROCESSING:
            raise ValueError("Document is not in processing state")

        try:
            storage_path = document.storage_path
            patient_id = document.patient_id
            extracted_pages = extract_document_text(storage_path)

            if not extracted_pages:
                raise ValueError("Document contains no extractable text")

            chunks = chunk_document(
                pages=extracted_pages,
                document_id=document_id,
                patient_id=patient_id,
            )

            chunk_count = save_document_chunks(
                db=db,
                document_id=document_id,
                patient_id=patient_id,
                chunks=chunks,
            )

            document.status = Status.READY
            document.error_message = None
            db.commit()

        except Exception: # noqa: BLE001
            db.rollback()
            document.status = Status.FAILED
            document.error_message = "Document processing failed"
            db.commit()

            logger.error(
                "Document %s processing failed",
                document_id,
            )

        else:
            logger.info(
                "Document %s successfully processed with %s chunks",
                document_id,
                chunk_count,
            )