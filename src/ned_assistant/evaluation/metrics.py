"""Deterministic retrieval, bilingual, ambiguity, and unanswerable evaluation metrics."""

from __future__ import annotations

from pydantic import BaseModel, Field

from ned_assistant.evaluation.dataset import EvalCase
from ned_assistant.retrieval.hybrid import RetrievalResult


class CaseEvalResult(BaseModel):
    """Measured retrieval outcome for a single evaluation case."""

    case_id: str
    category: str
    language: str
    mode: str
    retrieved_pages: list[int] = Field(default_factory=list)
    page_hit: bool | None = None
    reciprocal_rank: float | None = None
    keyword_coverage: float | None = None
    ambiguity_correct: bool | None = None
    ood_correct: bool | None = None
    latency_ms: float = 0.0


class EvalSummary(BaseModel):
    """Aggregate benchmark summary across all cases."""

    config_name: str
    total_cases: int
    answerable_cases: int
    page_hit_rate: float
    mrr: float
    mean_keyword_coverage: float
    english_page_hit_rate: float
    roman_urdu_page_hit_rate: float
    ood_detection_rate: float
    ambiguity_detection_rate: float
    mean_latency_ms: float


def compute_case_retrieval_metrics(
    case: EvalCase,
    result: RetrievalResult,
    latency_ms: float = 0.0,
) -> CaseEvalResult:
    """Compute exact page hit, MRR, keyword coverage, and OOD/ambiguity accuracy."""
    retrieved_pages = [c.printed_page for c in result.chunks]

    if case.expect_unanswerable:
        return CaseEvalResult(
            case_id=case.id,
            category=case.category,
            language=case.language,
            mode=result.mode,
            retrieved_pages=retrieved_pages,
            ood_correct=result.is_low_confidence or result.query.is_likely_out_of_domain,
            latency_ms=round(latency_ms, 2),
        )

    expected_set = set(case.expected_pages)
    rr = 0.0
    for rank, page in enumerate(retrieved_pages, start=1):
        if page in expected_set:
            rr = 1.0 / rank
            break

    combined_text = "\n".join(c.text for c in result.chunks).lower()
    if case.expected_keywords:
        hits = sum(1 for kw in case.expected_keywords if kw.lower() in combined_text)
        kw_cov = hits / len(case.expected_keywords)
    else:
        kw_cov = 1.0

    ambiguity_ok = (
        result.query.is_likely_ambiguous == case.expect_ambiguous
        if case.expect_ambiguous
        else None
    )

    return CaseEvalResult(
        case_id=case.id,
        category=case.category,
        language=case.language,
        mode=result.mode,
        retrieved_pages=retrieved_pages,
        page_hit=rr > 0.0,
        reciprocal_rank=round(rr, 4),
        keyword_coverage=round(kw_cov, 4),
        ambiguity_correct=ambiguity_ok,
        latency_ms=round(latency_ms, 2),
    )


def summarize_eval_results(config_name: str, results: list[CaseEvalResult]) -> EvalSummary:
    """Aggregate case-level results into a clean summary report."""
    answerable = [r for r in results if r.page_hit is not None]
    en_cases = [r for r in answerable if r.language == "english"]
    ru_cases = [r for r in answerable if r.language in ("roman_urdu", "mixed")]
    ood_cases = [r for r in results if r.ood_correct is not None]
    amb_cases = [r for r in results if r.ambiguity_correct is not None]

    def _avg(values: list[float]) -> float:
        return round(sum(values) / len(values), 4) if values else 0.0

    return EvalSummary(
        config_name=config_name,
        total_cases=len(results),
        answerable_cases=len(answerable),
        page_hit_rate=_avg([1.0 if r.page_hit else 0.0 for r in answerable]),
        mrr=_avg([r.reciprocal_rank or 0.0 for r in answerable]),
        mean_keyword_coverage=_avg([r.keyword_coverage or 0.0 for r in answerable]),
        english_page_hit_rate=_avg([1.0 if r.page_hit else 0.0 for r in en_cases]),
        roman_urdu_page_hit_rate=_avg([1.0 if r.page_hit else 0.0 for r in ru_cases]),
        ood_detection_rate=_avg([1.0 if r.ood_correct else 0.0 for r in ood_cases]),
        ambiguity_detection_rate=_avg([1.0 if r.ambiguity_correct else 0.0 for r in amb_cases]),
        mean_latency_ms=_avg([r.latency_ms for r in results]),
    )
