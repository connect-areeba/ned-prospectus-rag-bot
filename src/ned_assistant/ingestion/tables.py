"""Table parsing and structured admission row normalization for prospectus pages."""

from __future__ import annotations

import re

from ned_assistant.ingestion.models import ProspectusPage

_FEE_LINE_RE = re.compile(
    r"^(?P<label>[A-Za-z][A-Za-z0-9\s().,/&\-]{2,80}?)\s+(?P<amount>(?:Rs\.?|US\$|\$)\s?[\d,]+(?:/-)?)\s*$"
)


def _split_md_cells(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|") and stripped.endswith("|"):
        return [c.strip() for c in stripped[1:-1].split("|")]
    return [c.strip() for c in stripped.split("|")]


def _is_separator_cells(cells: list[str]) -> bool:
    non_empty = [c for c in cells if c]
    if not non_empty:
        return False
    return all(set(c.replace(":", "").replace("-", "").replace(" ", "")) == set() for c in non_empty)


def parse_markdown_table_to_rows(
    table_lines: list[str],
    carried_headers: list[str] | None = None,
) -> tuple[list[str], list[str] | None]:
    """
    Convert a markdown table into self-contained key-value rows repeating column headers.
    Carries headers across consecutive table pages when a continuation table omits headers.
    """
    cleaned = [line.strip() for line in table_lines if line.strip()]
    if not cleaned:
        return [], carried_headers

    headers: list[str] = []
    start_row = 0

    for i in range(min(5, len(cleaned))):
        row = cleaned[i]
        if "|" not in row:
            continue
        cells = _split_md_cells(row)
        if _is_separator_cells(cells) and i > 0:
            prev_cells = _split_md_cells(cleaned[i - 1])
            headers = [c for c in prev_cells if c]
            start_row = i + 1
            break

    if not headers and carried_headers:
        headers = carried_headers
        start_row = 0

    if not headers:
        return cleaned, None

    row_sentences: list[str] = []
    category_context = ""

    for line in cleaned[start_row:]:
        if "|" not in line:
            continue
        cells = _split_md_cells(line)
        non_empty = [c for c in cells if c]
        if not non_empty or _is_separator_cells(cells):
            continue

        if len(non_empty) == 1 and non_empty[0].startswith("**"):
            category_context = non_empty[0].replace("**", "").strip()
            continue

        pairs: list[str] = []
        if category_context:
            pairs.append(f"Category: {category_context}")

        for header, value in zip(headers, cells, strict=False):
            if header and value and value != "-":
                pairs.append(f"{header}: {value}")

        if pairs:
            row_sentences.append(" | ".join(pairs))

    return row_sentences, headers


def normalize_structured_fee_lines(text: str) -> str:
    """Normalize plain-text fee table rows (label + Rs./US$ amount) for better lexical matching."""
    out_lines: list[str] = []
    for line in text.split("\n"):
        match = _FEE_LINE_RE.match(line.strip())
        if match:
            label = re.sub(r"\s{2,}", " ", match.group("label").strip())
            amount = re.sub(r"\s+", " ", match.group("amount").strip())
            out_lines.append(f"{label}: {amount}")
        else:
            out_lines.append(line)
    return "\n".join(out_lines)


def process_page_tables_and_text(
    pages: list[ProspectusPage],
) -> tuple[list[ProspectusPage], int]:
    """
    Transform markdown tables into self-contained repeated-header rows and normalize
    structured fee lines across all pages. Returns (processed_pages, table_count).
    """
    processed: list[ProspectusPage] = []
    carried_headers: list[str] | None = None
    table_count = 0

    for page in pages:
        lines = page.text.split("\n")
        new_lines: list[str] = []
        table_buffer: list[str] = []
        in_table = False

        for line in lines:
            stripped = line.strip()
            if stripped.startswith("|") and "|" in stripped[1:]:
                in_table = True
                table_buffer.append(stripped)
            else:
                if in_table and table_buffer:
                    rows, headers = parse_markdown_table_to_rows(table_buffer, carried_headers)
                    if rows:
                        new_lines.append("\n[Table Data]:\n" + "\n".join(rows) + "\n")
                        table_count += 1
                    carried_headers = headers
                    table_buffer = []
                    in_table = False
                new_lines.append(line)

        if in_table and table_buffer:
            rows, headers = parse_markdown_table_to_rows(table_buffer, carried_headers)
            if rows:
                new_lines.append("\n[Table Data]:\n" + "\n".join(rows) + "\n")
                table_count += 1
            carried_headers = headers

        normalized_text = normalize_structured_fee_lines("\n".join(new_lines))
        processed.append(page.model_copy(update={"text": normalized_text}))

    return processed, table_count
