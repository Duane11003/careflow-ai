
from pathlib import Path
from unittest.mock import MagicMock, patch

from app.services.document_extraction_service import extract_document_text


def mock_pdf_pages(texts: list[str | None]) -> MagicMock:
    reader = MagicMock()

    reader.pages = []

    for text in texts:
        page = MagicMock()
        page.extract_text.return_value = text
        reader.pages.append(page)

    return reader


def test_extract_single_page():
    reader = mock_pdf_pages(["Patient discharge summary"])

    with patch(
        "app.services.document_extraction_service.PdfReader",
        return_value=reader,
    ):
        result = extract_document_text(Path("test.pdf"))

    assert result == [
        {"page": 1, "text": "Patient discharge summary"}
    ]


def test_extract_multiple_pages():
    reader = mock_pdf_pages([
        "Patient information",
        "Medication instructions",
        "Follow-up appointments",
    ])

    with patch(
        "app.services.document_extraction_service.PdfReader",
        return_value=reader,
    ):
        result = extract_document_text("test.pdf")

    assert result == [
        {"page": 1, "text": "Patient information"},
        {"page": 2, "text": "Medication instructions"},
        {"page": 3, "text": "Follow-up appointments"},
    ]


def test_skip_blank_pages_preserve_page_numbers():
    reader = mock_pdf_pages([
        "Patient information",
        "",
        "   ",
        None,
        "Discharge instructions",
    ])

    with patch(
        "app.services.document_extraction_service.PdfReader",
        return_value=reader,
    ):
        result = extract_document_text("test.pdf")

    assert result == [
        {"page": 1, "text": "Patient information"},
        {"page": 5, "text": "Discharge instructions"},
    ]


def test_pdf_without_extractable_text():
    reader = mock_pdf_pages(["", None, "   "])

    with patch(
        "app.services.document_extraction_service.PdfReader",
        return_value=reader,
    ):
        result = extract_document_text("test.pdf")

    assert result == []
