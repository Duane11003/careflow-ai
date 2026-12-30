import shutil
import uuid
from pathlib import Path

from fastapi import UploadFile


def save_document(file: UploadFile, storage_dir: Path | None = None) -> str:
    if storage_dir is None:
        storage_dir = Path(__file__).resolve().parents[2] / "storage" / "documents"

    storage_dir.mkdir(parents=True, exist_ok=True)

    file_name = str(uuid.uuid4())
    full_path = storage_dir / file_name

    with full_path.open("wb") as destination:
        shutil.copyfileobj(file.file, destination)

    return str(full_path)