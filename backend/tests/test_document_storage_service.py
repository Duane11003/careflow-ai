
from io import BytesIO
from pathlib import Path

from fastapi import UploadFile

from app.services.document_storage_service import save_document


def test_save_document_creates_file(tmp_path: Path):
    content = b"%PDF-1.4 fake PDF content"

    file = UploadFile(
        filename="discharge-summary.pdf",
        file=BytesIO(content),
    )

    saved_path = save_document(file, storage_dir=tmp_path)

    assert Path(saved_path).exists()
    assert Path(saved_path).is_file()


def test_save_document_preserves_contents(tmp_path: Path):
    content = b"%PDF-1.4 test document contents"

    file = UploadFile(
        filename="test.pdf",
        file=BytesIO(content),
    )

    saved_path = save_document(file, storage_dir=tmp_path)

    assert Path(saved_path).read_bytes() == content


def test_save_document_generates_unique_filenames(tmp_path: Path):
    file1 = UploadFile(
        filename="document.pdf",
        file=BytesIO(b"First document"),
    )

    file2 = UploadFile(
        filename="document.pdf",
        file=BytesIO(b"Second document"),
    )

    path1 = save_document(file1, storage_dir=tmp_path)
    path2 = save_document(file2, storage_dir=tmp_path)

    assert path1 != path2
    assert Path(path1).exists()
    assert Path(path2).exists()


def test_save_document_creates_storage_directory(tmp_path: Path):
    storage_dir = tmp_path / "documents"

    file = UploadFile(
        filename="document.pdf",
        file=BytesIO(b"Test content"),
    )

    saved_path = save_document(file, storage_dir=storage_dir)

    assert storage_dir.exists()
    assert Path(saved_path).exists()
