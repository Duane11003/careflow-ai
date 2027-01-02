from app.database import SessionLocal
from app.models.document import Document, Status


def process_document(document_id: int) -> None:
    with SessionLocal() as db:
        document = db.get(Document, document_id)

        if document is None:
            raise ValueError(f"Document {document_id} is not found")

        if document.status != Status.PROCESSING:
            raise ValueError("Document is not in processing state")