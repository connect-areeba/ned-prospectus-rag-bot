"""Benchmark runner comparing baseline vs upgraded retrieval configurations."""

from __future__ import annotations

import json
import time
from pathlib import Path

from ned_assistant.config import Settings, get_settings
from ned_assistant.evaluation.dataset import EvalCase, load_eval_dataset
from ned_assistant.evaluation.metrics import (
    CaseEvalResult,
    EvalSummary,
    compute_case_retrieval_metrics,
    summarize_eval_results,
)
from ned_assistant.retrieval.hybrid import HybridRetriever, RetrievalResult
from ned_assistant.retrieval.normalizer import NormalizedQuery
from ned_assistant.retrieval.reranker import RetrievedChunk


def _run_raw_bm25_baseline(
    retriever: HybridRetriever,
    cases: list[EvalCase],
    top_k: int = 5,
) -> tuple[EvalSummary, list[CaseEvalResult]]:
    """Baseline: raw BM25 on unexpanded query without bilingual glossary or reranking."""
    results: list[CaseEvalResult] = []
    for case in cases:
        t0 = time.perf_counter()
        raw_hits = retriever.bm25_index.query(case.query, top_k=top_k)
        chunks = [
            RetrievedChunk(
                chunk_id=cid,
                text=doc,
                pdf_page=int(meta.get("pdf_page", 1)),
                printed_page=int(meta.get("printed_page", 1)),
                section=str(meta.get("section", "General")),
                bm25_score=float(score),
                score=float(score),
                rerank_score=float(score),
                metadata=meta,
            )
            for cid, doc, meta, score in raw_hits
        ]
        res = RetrievalResult(
            query=NormalizedQuery(
                original=case.query,
                cleaned=case.query,
                expanded=case.query,
                language=case.language,
                exact_codes=[],
                is_likely_ambiguous=False,
                is_likely_out_of_domain=False,
            ),
            chunks=chunks,
            mode="bm25_only" if chunks else "empty",
            top_score=chunks[0].score if chunks else 0.0,
            is_low_confidence=not chunks,
        )
        latency = (time.perf_counter() - t0) * 1000
        results.append(compute_case_retrieval_metrics(case, res, latency_ms=latency))
    return summarize_eval_results("baseline_raw_bm25", results), results


def _run_retriever_config(
    name: str,
    retriever: HybridRetriever,
    cases: list[EvalCase],
    top_k: int = 5,
    use_dense: bool = True,
    use_bm25: bool = True,
    use_rerank: bool = True,
) -> tuple[EvalSummary, list[CaseEvalResult]]:
    results: list[CaseEvalResult] = []
    for case in cases:
        t0 = time.perf_counter()
        res = retriever.retrieve(
            case.query,
            top_k=top_k,
            use_dense=use_dense,
            use_bm25=use_bm25,
            use_rerank=use_rerank,
        )
        latency = (time.perf_counter() - t0) * 1000
        results.append(compute_case_retrieval_metrics(case, res, latency_ms=latency))
    return summarize_eval_results(name, results), results


def run_retrieval_benchmark(
    dataset_path: Path | str = Path("eval") / "dataset.json",
    output_dir: Path | str | None = Path("eval") / "results",
    settings: Settings | None = None,
    top_k: int = 5,
    include_dense: bool = True,
) -> dict[str, EvalSummary]:
    """Run baseline vs upgraded retrieval benchmarks and optionally persist JSON/Markdown reports."""
    cfg = settings or get_settings()
    cases = load_eval_dataset(dataset_path)
    retriever = HybridRetriever(settings=cfg)

    summaries: dict[str, EvalSummary] = {}
    all_details: dict[str, list[dict]] = {}

    # 1. Baseline: Raw BM25 (no bilingual expansion, no reranker, no OOD/ambiguity guards)
    s_base, d_base = _run_raw_bm25_baseline(retriever, cases, top_k=top_k)
    summaries[s_base.config_name] = s_base
    all_details[s_base.config_name] = [r.model_dump() for r in d_base]

    # 2. Upgraded Offline: Bilingual BM25 + Exact-Code Reranker + Guards
    s_bm25_up, d_bm25_up = _run_retriever_config(
        "upgraded_bilingual_bm25_rerank",
        retriever,
        cases,
        top_k=top_k,
        use_dense=False,
        use_bm25=True,
        use_rerank=True,
    )
    summaries[s_bm25_up.config_name] = s_bm25_up
    all_details[s_bm25_up.config_name] = [r.model_dump() for r in d_bm25_up]

    # 3. Full Hybrid (Dense + BM25 RRF + Bilingual + Reranker) if dense store is populated
    if include_dense and retriever.vector_store.count() > 0 and cfg.has_api_key:
        s_dense, d_dense = _run_retriever_config(
            "baseline_dense_only",
            retriever,
            cases,
            top_k=top_k,
            use_dense=True,
            use_bm25=False,
            use_rerank=False,
        )
        summaries[s_dense.config_name] = s_dense
        all_details[s_dense.config_name] = [r.model_dump() for r in d_dense]

        s_hyb, d_hyb = _run_retriever_config(
            "upgraded_hybrid_rrf_rerank",
            retriever,
            cases,
            top_k=top_k,
            use_dense=True,
            use_bm25=True,
            use_rerank=True,
        )
        summaries[s_hyb.config_name] = s_hyb
        all_details[s_hyb.config_name] = [r.model_dump() for r in d_hyb]

    if output_dir is not None:
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        payload = {
            "top_k": top_k,
            "summaries": {k: v.model_dump() for k, v in summaries.items()},
            "details": all_details,
        }
        (out / "benchmark_summary.json").write_text(
            json.dumps(payload, indent=2), encoding="utf-8"
        )

        lines = [
            "# NED Prospectus RAG Retrieval Benchmark Results",
            "",
            f"Evaluated on `{dataset_path}` (`top_k={top_k}`, {len(cases)} curated cases).",
            "",
            "| Configuration | Page Hit@5 | MRR@5 | Keyword Cov | EN Hit@5 | Roman Urdu Hit@5 | OOD Detect | Ambiguity Detect | Mean Latency (ms) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for s in summaries.values():
            lines.append(
                f"| `{s.config_name}` | {s.page_hit_rate:.1%} | {s.mrr:.3f} | "
                f"{s.mean_keyword_coverage:.1%} | {s.english_page_hit_rate:.1%} | "
                f"{s.roman_urdu_page_hit_rate:.1%} | {s.ood_detection_rate:.1%} | "
                f"{s.ambiguity_detection_rate:.1%} | {s.mean_latency_ms:.1f} |"
            )
        (out / "benchmark_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    return summaries
