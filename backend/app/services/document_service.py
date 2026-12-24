"""Document ingestion orchestration.

Flow: save file -> pending -> processing -> extract text -> chunk ->
embed -> persist chunks -> ready. Any failure along the way marks the
document failed with a clear error_message instead of leaving it stuck
or raising an unhandled error.
"""

import logging
import tempfile
from pathlib import Path

from app.core.config import settings
from app.models.chunk import ChunkRecord
from app.models.document import DocumentRecord, DocumentStatus, PageText
from app.services.chunk_store import chunk_store
from app.services.chunking import chunk_document
from app.services.document_store import document_store
from app.services.embedding_service import embedding_service
from app.services.llm_client import LLMUnavailableError
from app.services.pdf_extraction import PDFExtractionError, extract_text_by_page


logger = logging.getLogger(__name__)


def ingest_document(filename: str, contents: bytes) -> tuple[DocumentRecord, list[PageText]]:
    """Extract, chunk, embed, and persist a document end to end.

    Returns the final document record plus the extracted pages (empty
    list if any step failed).
    """
    record = DocumentRecord(
        filename=filename,
        # The PDF itself is not kept; only its chunks are stored.
        file_path="not-retained",
        file_size_bytes=len(contents),
        status=DocumentStatus.PENDING,
    )
    document_store.create(record)
    document_store.update_status(record.id, DocumentStatus.PROCESSING)

    try:
        # A temp directory, not NamedTemporaryFile: Windows cannot reopen an open temp file.
        with tempfile.TemporaryDirectory() as tmp_dir:
            pdf_path = Path(tmp_dir) / "upload.pdf"
            pdf_path.write_bytes(contents)
            pages = extract_text_by_page(str(pdf_path))
    except PDFExtractionError as exc:
        updated = document_store.update_status(
            record.id, DocumentStatus.FAILED, error_message=str(exc)
        )
        return updated, []

    chunk_drafts = chunk_document(pages, settings.chunk_size_words, settings.chunk_overlap_words)
    if not chunk_drafts:
        updated = document_store.update_status(
            record.id,
            DocumentStatus.FAILED,
            error_message="No chunkable text was produced from this document.",
        )
        return updated, []

    if len(chunk_drafts) > settings.max_chunks_per_document:
        updated = document_store.update_status(
            record.id,
            DocumentStatus.FAILED,
            error_message="This PDF is too long for the demo. Upload a single chapter instead.",
        )
        return updated, []

    try:
        embeddings = embedding_service.embed_texts([draft.chunk_text for draft in chunk_drafts])
        chunk_records = [
            ChunkRecord(
                document_id=record.id,
                chunk_index=draft.chunk_index,
                chunk_text=draft.chunk_text,
                embedding=embedding,
                page_number=draft.page_number,
                token_count=len(draft.chunk_text.split()),
            )
            for draft, embedding in zip(chunk_drafts, embeddings)
        ]
        chunk_store.insert_chunks(chunk_records)
    except Exception as exc:
        logger.exception("Embedding or storage failed")
        reason = str(exc) if isinstance(exc, LLMUnavailableError) else "Please try again."
        updated = document_store.update_status(
            record.id,
            DocumentStatus.FAILED,
            error_message=f"Embedding or storage failed. {reason}",
        )
        return updated, []

    updated = document_store.update_status(
        record.id, DocumentStatus.READY, page_count=len(pages)
    )
    return updated, pages
