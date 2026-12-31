"""Unit tests for numeric claim grounding verification against retrieved chunks."""

from __future__ import annotations

import pytest

from ned_assistant.generation.citations import verify_numeric_claims_against_chunks
from ned_assistant.generation.grounding import enforce_grounding_postcheck
from ned_assistant.retrieval.reranker import RetrievedChunk


@pytest.mark.unit
def test_verify_numeric_claims_accepts_grounded_and_flags_hallucinated_figures():
    chunks = [
        RetrievedChunk(
            chunk_id="c1",
            text="Admission fee is Rs. 51,930/- and minimum aggregate is 60% marks.",
            pdf_page=100,
            printed_page=93,
            section="8.1 FEE AND CHARGES",
        )
    ]
    assert (
        verify_numeric_claims_against_chunks(
            "The admission fee is Rs. 51,930/- and you need 60% marks.", chunks
        )
        == []
    )

    unverified = verify_numeric_claims_against_chunks(
        "The admission fee is Rs. 99,999/- and you need 85% marks.", chunks
    )
    assert "Rs.99,999" in unverified
    assert "85%" in unverified

    _, warnings = enforce_grounding_postcheck(
        "Fee is Rs. 99,999/- (p. 93).", chunks, "What is the fee?"
    )
    assert any("unverified_numeric_claims" in w for w in warnings)
