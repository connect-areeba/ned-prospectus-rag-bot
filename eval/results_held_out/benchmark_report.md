# NED Prospectus RAG Retrieval Benchmark Results

Evaluated on `eval\held_out_dataset.json` (`top_k=5`, 24 curated cases).

| Configuration | Page Hit@5 | MRR@5 | Keyword Cov | EN Hit@5 | Roman Urdu Hit@5 | OOD Detect | Ambiguity Detect | Mean Latency (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `baseline_raw_bm25` | 76.2% | 0.652 | 83.3% | 80.0% | 66.7% | 0.0% | 0.0% | 10.5 |
| `upgraded_bilingual_bm25_rerank` | 90.5% | 0.684 | 92.9% | 86.7% | 100.0% | 100.0% | 100.0% | 11.1 |
| `baseline_dense_only` | 95.2% | 0.740 | 95.2% | 93.3% | 100.0% | 100.0% | 100.0% | 731.7 |
| `upgraded_hybrid_rrf_rerank` | 95.2% | 0.857 | 100.0% | 93.3% | 100.0% | 100.0% | 100.0% | 652.5 |
