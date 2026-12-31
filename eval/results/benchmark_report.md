# NED Prospectus RAG Retrieval Benchmark Results

Evaluated on `eval\dataset.json` (`top_k=5`, 22 curated cases).

| Configuration | Page Hit@5 | MRR@5 | Keyword Cov | EN Hit@5 | Roman Urdu Hit@5 | OOD Detect | Ambiguity Detect | Mean Latency (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `baseline_raw_bm25` | 68.4% | 0.605 | 88.2% | 76.9% | 50.0% | 0.0% | 0.0% | 10.1 |
| `upgraded_bilingual_bm25_rerank` | 94.7% | 0.760 | 100.0% | 100.0% | 83.3% | 100.0% | 100.0% | 10.9 |
