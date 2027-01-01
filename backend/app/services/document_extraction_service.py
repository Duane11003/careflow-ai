from pathlib import Path
from typing import TypedDict

from pypdf import PdfReader


class ExtractedPage(TypedDict):
    page: int
    text: str


def extract_document_text(file_path: str | Path) -> list[ExtractedPage]:
    text_list: list[ExtractedPage] = []
    reader = PdfReader(file_path)
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if text and text.strip():
            text_list.append({"page": page_number, "text": text.strip()})

    return text_list