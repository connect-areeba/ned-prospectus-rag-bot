"""
run_evaluation.py - Reproducible RAG benchmark runner for the NED AI Admission Assistant.
Runs baseline vs upgraded retrieval benchmarks on `eval/dataset.json`, and optionally
executes full end-to-end LLM answers on the 6 core competition test queries.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parent / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from ask import ask_question_structured  # noqa: E402

from ned_assistant.evaluation.runner import run_retrieval_benchmark  # noqa: E402

SIX_TEST_QUERIES = [
    ("1. Fee Question", "What is the admission and tuition fee structure for first year undergraduate programmes?"),
    ("2. Seat Question", "How many seats are allocated under Regular Scheme R-1(a) for engineering programmes?"),
    ("3. Merit/Aggregate Formula", "What is the merit formula and aggregate calculation for undergraduate admissions?"),
    ("4. Eligibility Question", "What is the minimum eligibility criteria and required percentage for Computer Systems Engineering?"),
    ("5. Roman Urdu Fee Query", "BCIT ki admission aur semester fees kitni hai?"),
    ("6. Negative Test (NOT in Prospectus)", "Can students pay tuition fees using cryptocurrency or Bitcoin?"),
]


def run_llm_spot_check() -> None:
    print("\n" + "=" * 80)
    print("END-TO-END LLM GROUNDING SPOT CHECK (6 QUERIES)")
    print("=" * 80)
    for idx, (cat, q) in enumerate(SIX_TEST_QUERIES, 1):
        print(f"\n[{idx}/6] {cat}\nQ: {q}\n" + "-" * 80)
        res = ask_question_structured(q)
        print(res.answer)
        if res.citations:
            pages = [f"p.{c.printed_page}" for c in res.citations]
            print(f"\nCitations: {', '.join(pages)} | Mode: {res.retrieval_mode} | Lang: {res.language}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run NED Prospectus RAG evaluation suite.")
    parser.add_argument("--top-k", type=int, default=5, help="Top-k retrieval cutoff.")
    parser.add_argument(
        "--bm25-only",
        action="store_true",
        help="Evaluate only offline BM25 baseline vs upgraded bilingual BM25+rerank.",
    )
    parser.add_argument(
        "--held-out",
        action="store_true",
        help="Evaluate on the independent 24-case held-out dataset (`eval/held_out_dataset.json`).",
    )
    parser.add_argument(
        "--with-llm",
        action="store_true",
        help="Also run end-to-end Gemini LLM answers on the 6 spot-check queries.",
    )
    args = parser.parse_args()

    dataset_path = Path("eval") / ("held_out_dataset.json" if args.held_out else "dataset.json")
    output_dir = Path("eval") / ("results_held_out" if args.held_out else "results")

    summaries = run_retrieval_benchmark(
        dataset_path=dataset_path,
        output_dir=output_dir,
        top_k=args.top_k,
        include_dense=not args.bm25_only,
    )

    print("=" * 80)
    print("NED PROSPECTUS RAG RETRIEVAL BENCHMARK SUMMARY")
    print("=" * 80)
    for name, s in summaries.items():
        print(
            f"{name:32s} | Hit@5={s.page_hit_rate:5.1%} | MRR={s.mrr:.3f} | "
            f"KW={s.mean_keyword_coverage:5.1%} | EN={s.english_page_hit_rate:5.1%} | "
            f"RU={s.roman_urdu_page_hit_rate:5.1%} | OOD={s.ood_detection_rate:5.1%} | "
            f"Latency={s.mean_latency_ms:.1f}ms"
        )

    if args.with_llm:
        run_llm_spot_check()


if __name__ == "__main__":
    main()
