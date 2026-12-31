# RAG Evaluation Methodology

## Datasets

We maintain two strictly separated evaluation suites:

1. **Development Set (`eval/dataset.json` — 22 cases)**: Used during engineering iteration to verify core admission topics (fees, seats, merit formula, eligibility, documents, TIEST, Roman Urdu, mixed queries, ambiguity, and out-of-scope queries).
2. **Independent Held-Out Set (`eval/held_out_dataset.json` — 24 cases)**: Unseen queries covering additional departments, fee line items, policy nuances, Roman Urdu spelling variants (`feesein`, `daakhla`, `kaghazat`, `scholership`), ambiguity, and out-of-scope queries. **Never tune glossary or reranker weights against this file.**

## Metrics

- **Page Hit@5**: Fraction of answerable queries where at least one expected printed prospectus page appears in the top-5 retrieved chunks.
- **MRR@5**: Mean Reciprocal Rank of the first relevant printed page in the top-5 results.
- **Keyword Coverage**: Fraction of expected verbatim factual keywords (e.g., `51,930`, `60%`, `Domicile`) present across the top-5 retrieved chunks.
- **EN / Roman Urdu Hit@5**: Language-stratified Page Hit@5.
- **OOD Detection Rate**: Fraction of unanswerable/out-of-scope queries flagged as low-confidence or out-of-domain.
- **Ambiguity Detection Rate**: Fraction of underspecified scheme-fee queries flagged for clarification.

## Reproducing Benchmarks

```bash
# Dev set (4-way comparison if vector_store.db + GEMINI_API_KEY are present)
python run_evaluation.py

# Offline BM25-only comparison (zero API calls)
python run_evaluation.py --bm25-only

# Independent held-out generalization benchmark
python run_evaluation.py --held-out
```
