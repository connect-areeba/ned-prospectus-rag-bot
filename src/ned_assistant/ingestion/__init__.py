"""Document ingestion, table structuring, chunking, and validation."""

from ned_assistant.ingestion.chunker import chunk_document_structure_aware, deduplicate_chunks
from ned_assistant.ingestion.loader import (
    clean_page_text,
    get_printed_page,
    is_page_garbled,
    load_pages_from_cache,
    load_pages_from_ocr_txt,
    load_prospectus_pages,
)
from ned_assistant.ingestion.models import (
    DocumentChunk,
    IngestionValidationReport,
    ProspectusPage,
)
from ned_assistant.ingestion.tables import (
    parse_markdown_table_to_rows,
    process_page_tables_and_text,
)
from ned_assistant.ingestion.validator import validate_ingestion

__all__ = [
    "DocumentChunk",
    "IngestionValidationReport",
    "ProspectusPage",
    "chunk_document_structure_aware",
    "clean_page_text",
    "deduplicate_chunks",
    "get_printed_page",
    "is_page_garbled",
    "load_pages_from_cache",
    "load_pages_from_ocr_txt",
    "load_prospectus_pages",
    "parse_markdown_table_to_rows",
    "process_page_tables_and_text",
    "validate_ingestion",
]
