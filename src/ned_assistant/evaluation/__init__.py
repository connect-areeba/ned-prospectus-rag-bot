"""Reproducible RAG evaluation dataset, metrics, and baseline-vs-upgraded benchmark runner."""

from ned_assistant.evaluation.dataset import EvalCase, load_eval_dataset
from ned_assistant.evaluation.metrics import (
    CaseEvalResult,
    EvalSummary,
    compute_case_retrieval_metrics,
    summarize_eval_results,
)
from ned_assistant.evaluation.runner import run_retrieval_benchmark

__all__ = [
    "CaseEvalResult",
    "EvalCase",
    "EvalSummary",
    "compute_case_retrieval_metrics",
    "load_eval_dataset",
    "run_retrieval_benchmark",
    "summarize_eval_results",
]
