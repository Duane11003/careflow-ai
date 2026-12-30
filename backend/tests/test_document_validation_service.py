
from io import BytesIO

import pytest
from fastapi import UploadFile

from app.services.document_validation_service import (
    MAX_FILE_SIZE,
    validate_document,
)


def make_upload_file(content: bytes) -> UploadFile:
    return UploadFile(
        filename="test.pdf",
        file=BytesIO(content),
    )


def test_valid_pdf_passes_validation():
    file = make_upload_file(b"%PDF-1.7 test PDF content")

    validate_document(file)

    assert file.file.tell() == 0


def test_empty_file_is_rejected():
    file = make_upload_file(b"")

    with pytest.raises(ValueError, match="File is empty"):
        validate_document(file)


def test_invalid_pdf_signature_is_rejected():
    file = make_upload_file(b"This is not a PDF")

    with pytest.raises(ValueError, match="Invalid PDF"):
        validate_document(file)


def test_oversized_pdf_is_rejected():
    content = b"%PDF-" + b"x" * MAX_FILE_SIZE

    file = make_upload_file(content)

    with pytest.raises(ValueError, match="File is too big"):
        validate_document(file)


def test_file_pointer_resets_after_success():
    file = make_upload_file(b"%PDF-1.7 test content")

    file.file.seek(10)

    validate_document(file)

    assert file.file.tell() == 0


def test_file_pointer_resets_after_failure():
    file = make_upload_file(b"Invalid content")

    with pytest.raises(ValueError):
        validate_document(file)

    assert file.file.tell() == 0


def test_file_at_size_limit_is_accepted():
    content = b"%PDF-" + b"x" * (MAX_FILE_SIZE - 5)

    file = make_upload_file(content)

    validate_document(file)

    assert file.file.tell() == 0
