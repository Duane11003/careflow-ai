from fastapi import UploadFile

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MiB


def validate_document(file: UploadFile) -> str:
    try:
        file.file.seek(0)

        filename = file.filename
        if not filename or not filename.strip():
            raise ValueError("Filename is required")

        header = file.file.read(5)

        if not header:
            raise ValueError("File is empty")

        if header != b"%PDF-":
            raise ValueError("Invalid PDF")

        file.file.seek(0, 2)
        file_size = file.file.tell()

        if file_size > MAX_FILE_SIZE:
            raise ValueError("File is too big")

    finally:
        file.file.seek(0)

    return filename