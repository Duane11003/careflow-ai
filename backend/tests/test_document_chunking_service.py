
import pytest
from app.services.document_chunking_service import chunk_document
from app.services.document_extraction_service import ExtractedPage


def test_text_shorter_than_chunk_size():
    pages: list[ExtractedPage] = [
        {"page": 1, "text": "Patient discharged successfully"}
    ]

    chunks = chunk_document(
        pages=pages,
        document_id=1,
        patient_id=10,
        chunk_size=10,
        chunk_overlap=2,
    )

    assert len(chunks) == 1
    assert chunks[0] == {
        "document_id": 1,
        "patient_id": 10,
        "page": 1,
        "chunk_index": 0,
        "text": "Patient discharged successfully",
    }


def test_chunk_overlap():
    words = [f"word{i}" for i in range(1, 13)]

    pages: list[ExtractedPage] = [
        {"page": 1, "text": " ".join(words)}
    ]

    chunks = chunk_document(
        pages=pages,
        document_id=1,
        patient_id=10,
        chunk_size=5,
        chunk_overlap=2,
    )

    assert len(chunks) == 4

    assert chunks[0]["text"] == "word1 word2 word3 word4 word5"
    assert chunks[1]["text"] == "word4 word5 word6 word7 word8"
    assert chunks[2]["text"] == "word7 word8 word9 word10 word11"
    assert chunks[3]["text"] == "word10 word11 word12"

    assert [chunk["chunk_index"] for chunk in chunks] == [0, 1, 2, 3]


def test_multiple_pages_preserve_page_numbers():
    pages: list[ExtractedPage] = [
        {"page": 1, "text": "one two three four five six"},
        {"page": 3, "text": "seven eight nine ten"},
    ]

    chunks = chunk_document(
        pages=pages,
        document_id=5,
        patient_id=20,
        chunk_size=4,
        chunk_overlap=1,
    )

    assert len(chunks) == 3
    assert [chunk["page"] for chunk in chunks] == [1, 1, 3]
    assert [chunk["chunk_index"] for chunk in chunks] == [0, 1, 2]

    assert chunks[0]["text"] == "one two three four"
    assert chunks[1]["text"] == "four five six"
    assert chunks[2]["text"] == "seven eight nine ten"

    assert all(chunk["document_id"] == 5 for chunk in chunks)
    assert all(chunk["patient_id"] == 20 for chunk in chunks)


def test_empty_pages_generate_no_chunks():
    pages: list[ExtractedPage] = [
        {"page": 1, "text": ""},
        {"page": 2, "text": "   "},
    ]

    chunks = chunk_document(
        pages=pages,
        document_id=1,
        patient_id=10,
    )

    assert chunks == []


@pytest.mark.parametrize(
    "chunk_size, chunk_overlap",
    [
        (0, 0),
        (-1, 0),
        (5, -1),
        (5, 5),
        (5, 6),
    ],
)
def test_invalid_chunk_configuration(chunk_size, chunk_overlap):
    pages: list[ExtractedPage] = [
        {"page": 1, "text": "Patient discharge summary"}
    ]

    with pytest.raises(ValueError):
        chunk_document(
            pages=pages,
            document_id=1,
            patient_id=10,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
