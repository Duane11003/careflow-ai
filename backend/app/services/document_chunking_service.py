
from typing import TypedDict

from app.services.document_extraction_service import ExtractedPage


class DocumentChunk(TypedDict):
    document_id: int
    patient_id: int
    page: int
    chunk_index: int
    text: str


def chunk_document(
    pages: list[ExtractedPage],
    document_id: int,
    patient_id: int,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> list[DocumentChunk]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if not 0 <= chunk_overlap < chunk_size:
        raise ValueError("chunk_overlap must be between 0 and chunk_size")

    chunks: list[DocumentChunk] = []
    chunk_index = 0
    step = chunk_size - chunk_overlap

    for page in pages:
        words = page["text"].split()

        for start in range(0, len(words), step):
            chunk_words = words[start:start + chunk_size]

            if not chunk_words:
                break

            chunks.append({
                "document_id": document_id,
                "patient_id": patient_id,
                "page": page["page"],
                "chunk_index": chunk_index,
                "text": " ".join(chunk_words),
            })

            chunk_index += 1

            if start + chunk_size >= len(words):
                break

    return chunks
