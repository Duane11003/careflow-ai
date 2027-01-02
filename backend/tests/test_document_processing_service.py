import pytest
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.models.document import Document, Status
from app.models.document_chunk import DocumentChunk
from app.services import document_processing_service


@pytest.fixture
def document(db_session: Session):
    document = Document(
        patient_id=1,
        filename="discharge-summary.pdf",
        storage_path="/tmp/test-document.pdf",
        status=Status.PROCESSING,
        error_message="Previous processing error",
    )

    db_session.add(document)
    db_session.commit()
    db_session.refresh(document)

    return document


@pytest.fixture(autouse=True)
def override_session(db_session: Session, monkeypatch):
    test_session = sessionmaker(bind=db_session.get_bind())

    monkeypatch.setattr(
        document_processing_service,
        "SessionLocal",
        test_session,
    )


@pytest.fixture
def mock_extraction(monkeypatch):
    monkeypatch.setattr(
        document_processing_service,
        "extract_document_text",
        lambda _: [
            {"page": 1, "text": "Patient discharge instructions."},
        ],
    )


def get_stored_chunks(
    db_session: Session,
    document_id: int,
) -> list[DocumentChunk]:
    return list(
        db_session.scalars(
            select(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
        ).all()
    )


def assert_processing_failed(
    db_session: Session,
    document: Document,
):
    db_session.refresh(document)

    assert document.status == Status.FAILED
    assert document.error_message == "Document processing failed"


def test_process_document_success(
    db_session: Session,
    document: Document,
    mock_extraction,
):
    document_processing_service.process_document(document.id)

    db_session.refresh(document)

    chunks = get_stored_chunks(db_session, document.id)

    assert document.status == Status.READY
    assert document.error_message is None
    assert len(chunks) == 1
    assert chunks[0].text == "Patient discharge instructions."
    assert chunks[0].document_id == document.id
    assert chunks[0].patient_id == document.patient_id
    assert chunks[0].page == 1
    assert chunks[0].chunk_index == 0


def test_process_document_not_found():
    with pytest.raises(ValueError, match="is not found"):
        document_processing_service.process_document(99999)


@pytest.mark.parametrize(
    "status",
    [Status.PENDING, Status.READY, Status.FAILED],
)
def test_process_document_invalid_status(
    db_session: Session,
    document: Document,
    status: Status,
):
    document.status = status
    db_session.commit()

    with pytest.raises(
        ValueError,
        match="not in processing state",
    ):
        document_processing_service.process_document(document.id)

    db_session.refresh(document)

    assert document.status == status
    assert document.error_message == "Previous processing error"
    assert get_stored_chunks(db_session, document.id) == []


def test_process_document_no_extractable_text(
    db_session: Session,
    document: Document,
    monkeypatch,
):
    monkeypatch.setattr(
        document_processing_service,
        "extract_document_text",
        lambda _: [],
    )

    document_processing_service.process_document(document.id)

    assert_processing_failed(db_session, document)
    assert get_stored_chunks(db_session, document.id) == []


def test_process_document_extraction_failure(
    db_session: Session,
    document: Document,
    monkeypatch,
):
    def fail_extraction(*args, **kwargs):
        raise RuntimeError("Simulated extraction failure")

    monkeypatch.setattr(
        document_processing_service,
        "extract_document_text",
        fail_extraction,
    )

    document_processing_service.process_document(document.id)

    assert_processing_failed(db_session, document)
    assert get_stored_chunks(db_session, document.id) == []


def test_process_document_chunking_failure(
    db_session: Session,
    document: Document,
    mock_extraction,
    monkeypatch,
):
    def fail_chunking(*args, **kwargs):
        raise RuntimeError("Simulated chunking failure")

    monkeypatch.setattr(
        document_processing_service,
        "chunk_document",
        fail_chunking,
    )

    document_processing_service.process_document(document.id)

    assert_processing_failed(db_session, document)
    assert get_stored_chunks(db_session, document.id) == []


def test_process_document_persistence_failure(
    db_session: Session,
    document: Document,
    mock_extraction,
    monkeypatch,
):
    def fail_persistence(*args, **kwargs):
        raise SQLAlchemyError("Simulated persistence failure")

    monkeypatch.setattr(
        document_processing_service,
        "save_document_chunks",
        fail_persistence,
    )

    document_processing_service.process_document(document.id)

    assert_processing_failed(db_session, document)
    assert get_stored_chunks(db_session, document.id) == []


def test_process_document_rolls_back_partial_chunks(
    db_session: Session,
    document: Document,
    mock_extraction,
    monkeypatch,
):
    original_save = document_processing_service.save_document_chunks

    def save_then_fail(*args, **kwargs):
        original_save(*args, **kwargs)
        raise SQLAlchemyError("Failure after chunk persistence")

    monkeypatch.setattr(
        document_processing_service,
        "save_document_chunks",
        save_then_fail,
    )

    document_processing_service.process_document(document.id)

    assert_processing_failed(db_session, document)
    assert get_stored_chunks(db_session, document.id) == []


def test_process_document_preserves_existing_chunks_on_failure(
    db_session: Session,
    document: Document,
    mock_extraction,
    monkeypatch,
):
    existing_chunk = DocumentChunk(
        document_id=document.id,
        patient_id=document.patient_id,
        page=1,
        chunk_index=0,
        text="Previously stored chunk",
    )

    db_session.add(existing_chunk)
    db_session.commit()

    original_save = document_processing_service.save_document_chunks

    def save_then_fail(*args, **kwargs):
        original_save(*args, **kwargs)
        raise SQLAlchemyError("Failure during chunk replacement")

    monkeypatch.setattr(
        document_processing_service,
        "save_document_chunks",
        save_then_fail,
    )

    document_processing_service.process_document(document.id)

    assert_processing_failed(db_session, document)

    chunks = get_stored_chunks(db_session, document.id)

    assert len(chunks) == 1
    assert chunks[0].text == "Previously stored chunk"


def test_process_document_commit_failure(
    db_session: Session,
    document: Document,
    mock_extraction,
    monkeypatch,
):
    class FailingCommitSession(Session):
        def commit(self):
            if any(
                isinstance(obj, Document)
                and obj.status == Status.READY
                for obj in self.dirty
            ):
                self.flush()
                raise SQLAlchemyError("Simulated commit failure")

            super().commit()

    test_session = sessionmaker(
        bind=db_session.get_bind(),
        class_=FailingCommitSession,
    )

    monkeypatch.setattr(
        document_processing_service,
        "SessionLocal",
        test_session,
    )

    document_processing_service.process_document(document.id)

    assert_processing_failed(db_session, document)
    assert get_stored_chunks(db_session, document.id) == []