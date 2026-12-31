"""Validation checks for extracted prospectus pages and chunks."""

from __future__ import annotations

from ned_assistant.ingestion.models import (
    DocumentChunk,
    IngestionValidationReport,
    ProspectusPage,
)

# Source-grounded markers verified directly in data/UGProspectus2025_ocr.txt
CRITICAL_PROSPECTUS_MARKERS: tuple[tuple[str, str], ...] = (
    ("general_guidance", "4.1 GENERAL GUIDANCE"),
    ("eligibility_conditions", "4.2 ELIGIBILITY CONDITIONS"),
    ("foreign_equivalence", "4.3 EQUIVALENCE OF FOREIGN EXAMINATIONS"),
    ("fee_and_charges", "8.1 FEE AND CHARGES"),
    ("fee_refund_policy", "8.6 FEE REFUND POLICY"),
    ("admission_fee_local", "51,930"),
    ("admission_fee_bsct", "56,390"),
    ("tiest_campus", "TIEST"),
    ("merit_section", "MERIT"),
)


def validate_ingestion(
    pages: list[ProspectusPage],
    chunks: list[DocumentChunk],
    duplicate_chunks_removed: int = 0,
    table_sections_converted: int = 0,
    expected_min_pages: int = 100,
) -> IngestionValidationReport:
    """Audit extracted prospectus pages and chunks against expected source invariants."""
    empty_pages = [p.pdf_page for p in pages if not p.text.strip()]
    short_pages = [p.pdf_page for p in pages if 0 < len(p.text.strip()) < 100]
    garbled_pages = [p.pdf_page for p in pages if p.is_garbled]

    combined_chunks = "\n".join(c.text for c in chunks)
    combined_upper = combined_chunks.upper()

    missing_markers: list[str] = []
    for label, marker in CRITICAL_PROSPECTUS_MARKERS:
        if marker.upper() not in combined_upper:
            missing_markers.append(f"{label} ({marker})")

    passed = (
        len(pages) >= expected_min_pages
        and len(chunks) > 0
        and len(missing_markers) == 0
    )

    return IngestionValidationReport(
        total_pages=len(pages),
        total_chunks=len(chunks),
        duplicate_chunks_removed=duplicate_chunks_removed,
        empty_pages=empty_pages,
        short_pages=short_pages,
        garbled_pages=garbled_pages,
        missing_critical_markers=missing_markers,
        table_sections_converted=table_sections_converted,
        passed=passed,
    )
