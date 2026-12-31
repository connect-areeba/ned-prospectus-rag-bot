"""Unit tests for query normalization, ambiguity/OOD flags, and reranking."""

from __future__ import annotations

import pytest

from ned_assistant.retrieval.normalizer import normalize_query
from ned_assistant.retrieval.reranker import RetrievedChunk, rerank_chunks


@pytest.mark.unit
def test_normalize_query_extracts_exact_codes_and_flags():
    q = normalize_query("How many seats are in R-1(a) under section 5.1?")
    assert "R-1(A)" in q.exact_codes
    assert "5.1" in q.exact_codes
    assert q.is_likely_out_of_domain is False


@pytest.mark.unit
def test_normalize_query_flags_out_of_domain_and_ambiguous_fee():
    ood = normalize_query("Can I pay tuition using Bitcoin or cryptocurrency?")
    assert ood.is_likely_out_of_domain is True

    ambiguous = normalize_query("What is the fee for Computer Systems?")
    assert ambiguous.is_likely_ambiguous is True

    clear = normalize_query("What is the Regular Scheme fee for Computer Systems?")
    assert clear.is_likely_ambiguous is False


@pytest.mark.unit
def test_rerank_chunks_boosts_exact_code_and_section_match():
    nq = normalize_query("What is the fee for SF-6?")
    c_generic = RetrievedChunk(
        chunk_id="c1",
        text="General university information about student societies and library hours.",
        pdf_page=20,
        printed_page=13,
        section="General",
        score=0.80,
    )
    c_exact = RetrievedChunk(
        chunk_id="c2",
        text="Self Finance Scheme SF-6 to SF-11 fee is Rs. 1,065,000/-.",
        pdf_page=100,
        printed_page=93,
        section="8.1 FEE AND CHARGES",
        score=0.72,
    )
    ranked = rerank_chunks(nq, [c_generic, c_exact], top_k=2)
    assert ranked[0].chunk_id == "c2"
    assert ranked[0].rerank_score > ranked[1].rerank_score
