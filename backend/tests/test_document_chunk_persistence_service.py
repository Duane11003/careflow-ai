from datetime import date

import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models.document import Document
from app.models.document_chunk import DocumentChunk as DocumentChunkModel
from app.models.patient import Patient
from app.services.document_chunk_persistence_service import save_document_chunks
from app.services.document_chunking_service import DocumentChunk


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    with Session(engine) as session:
        yield session

    engine.dispose()


@pytest.fixture
def document(db_session: Session):
    patient = Patient(
        first_name="Test",
        last_name="Patient",
        discharge_date=date(2027, 1, 1),
        follow_up_status="pending",
    )

    db_session.add(patient)
    db_session.flush()

    document = Document(
        patient_id=patient.id,
        filename="discharge-summary.pdf",
        storage_path="/tmp/test-document.pdf",
    )

    db_session.add(document)
    db_session.commit()
    db_session.refresh(document)

    return document


def make_chunks(
    document_id: int,
    patient_id: int,
    texts: list[str],
) -> list[DocumentChunk]:
    return [
        {
            "document_id": document_id,
            "patient_id": patient_id,
            "page": 1,
            "chunk_index": index,
            "text": text,
        }
        for index, text in enumerate(texts)
    ]


def get_stored_chunks(
    db_session: Session,
    document_id: int,
) -> list[DocumentChunkModel]:
    return list(
        db_session.scalars(
            select(DocumentChunkModel)
            .where(DocumentChunkModel.document_id == document_id)
            .order_by(DocumentChunkModel.chunk_index)
        ).all()
    )


def test_save_document_chunks(db_session: Session, document: Document):
    chunks = make_chunks(
        document.id,
        document.patient_id,
        ["First chunk", "Second chunk"],
    )

    count = save_document_chunks(
        db_session,
        document.id,
        document.patient_id,
        chunks,
    )

    db_session.commit()

    stored = get_stored_chunks(db_session, document.id)

    assert count == 2
    assert len(stored) == 2
    assert [chunk.text for chunk in stored] == [
        "First chunk",
        "Second chunk",
    ]
    assert [chunk.chunk_index for chunk in stored] == [0, 1]
    assert all(chunk.patient_id == document.patient_id for chunk in stored)


def test_document_not_found(db_session: Session, document: Document):
    with pytest.raises(
        ValueError,
        match="Document not found for this patient",
    ):
        save_document_chunks(
            db_session,
            document_id=99999,
            patient_id=document.patient_id,
            chunks=[],
        )


def test_document_belongs_to_different_patient(
    db_session: Session,
    document: Document,
):
    with pytest.raises(
        ValueError,
        match="Document not found for this patient",
    ):
        save_document_chunks(
            db_session,
            document_id=document.id,
            patient_id=99999,
            chunks=[],
        )


def test_invalid_chunk_metadata_preserves_existing_chunks(
    db_session: Session,
    document: Document,
):
    original = make_chunks(
        document.id,
        document.patient_id,
        ["Original chunk"],
    )

    save_document_chunks(
        db_session,
        document.id,
        document.patient_id,
        original,
    )

    db_session.commit()

    invalid = make_chunks(
        document.id,
        99999,
        ["Invalid chunk"],
    )

    with pytest.raises(
        ValueError,
        match="Chunk metadata does not match document",
    ):
        save_document_chunks(
            db_session,
            document.id,
            document.patient_id,
            invalid,
        )

    stored = get_stored_chunks(db_session, document.id)

    assert len(stored) == 1
    assert stored[0].text == "Original chunk"


def test_reprocessing_replaces_existing_chunks(
    db_session: Session,
    document: Document,
):
    original = make_chunks(
        document.id,
        document.patient_id,
        ["Old chunk 1", "Old chunk 2", "Old chunk 3"],
    )

    save_document_chunks(
        db_session,
        document.id,
        document.patient_id,
        original,
    )

    db_session.commit()

    replacement = make_chunks(
        document.id,
        document.patient_id,
        ["Updated chunk 1", "Updated chunk 2"],
    )

    count = save_document_chunks(
        db_session,
        document.id,
        document.patient_id,
        replacement,
    )

    db_session.commit()

    stored = get_stored_chunks(db_session, document.id)

    assert count == 2
    assert len(stored) == 2
    assert [chunk.text for chunk in stored] == [
        "Updated chunk 1",
        "Updated chunk 2",
    ]


def test_database_failure_rolls_back_deletion(
    db_session: Session,
    document: Document,
):
    original = make_chunks(
        document.id,
        document.patient_id,
        ["Original chunk"],
    )

    save_document_chunks(
        db_session,
        document.id,
        document.patient_id,
        original,
    )

    db_session.commit()

    replacement = make_chunks(
        document.id,
        document.patient_id,
        ["Replacement chunk"],
    )

    def simulate_database_failure(session, flush_context, instances):
        raise SQLAlchemyError("Simulated database failure")

    event.listen(
        db_session,
        "before_flush",
        simulate_database_failure,
    )

    try:
        with pytest.raises(SQLAlchemyError):
            save_document_chunks(
                db_session,
                document.id,
                document.patient_id,
                replacement,
            )
    finally:
        event.remove(
            db_session,
            "before_flush",
            simulate_database_failure,
        )

    db_session.rollback()

    stored = get_stored_chunks(db_session, document.id)

    assert len(stored) == 1
    assert stored[0].text == "Original chunk"


def test_save_document_chunks_does_not_commit(
    db_session: Session,
    document: Document,
):
    document_id = document.id
    patient_id = document.patient_id

    chunks = make_chunks(
        document_id,
        patient_id,
        ["First chunk"],
    )

    count = save_document_chunks(
        db_session,
        document_id,
        patient_id,
        chunks,
    )

    assert count == 1
    assert len(get_stored_chunks(db_session, document_id)) == 1

    db_session.rollback()

    stored = get_stored_chunks(db_session, document_id)

    assert len(stored) == 0