# NED Prospectus RAG Retrieval Benchmark Results

Evaluated on `eval\dataset.json` (`top_k=5`, 22 curated cases).

| Configuration | Page Hit@5 | MRR@5 | Keyword Cov | EN Hit@5 | Roman Urdu Hit@5 | OOD Detect | Ambiguity Detect | Mean Latency (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `baseline_raw_bm25` | 68.4% | 0.605 | 88.2% | 76.9% | 50.0% | 0.0% | 0.0% | 30.4 |
| `upgraded_bilingual_bm25_rerank` | 94.7% | 0.803 | 100.0% | 92.3% | 100.0% | 100.0% | 100.0% | 31.2 |
| `baseline_dense_only` | 100.0% | 0.903 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 688.4 |
| `upgraded_hybrid_rrf_rerank` | 100.0% | 0.899 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 499.7 |
