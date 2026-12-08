# Performance and Optimization

## Measured Metrics (2026-11-30)

### Frontend Production Bundle (`npm.cmd --prefix frontend run build`)
- **MVP Baseline (v1.0):** `403.39 kB` JS (`128.44 kB` gzipped), `10.86 kB` CSS (`2.63 kB` gzipped), built in `4.18s`.
- **Platform v2.0 (with Lit Web Components & Research Agent UI):** `431.26 kB` JS (`137.19 kB` gzipped), `10.99 kB` CSS (`2.65 kB` gzipped), built in `3.08s`.
- **Observation:** Adding `lit` + 3 Shadow DOM Web Components increased gzipped JS by only **8.75 kB**.

### Retrieval & Evaluation (`backend/evals/rag_eval.py`, 32 questions)
- **Mean Recall@3 (lexical BM25 + RRF baseline):** `0.7628`
- **Mean Precision@3:** `0.6538`
- **MRR:** `0.8077`
- **Insufficient-Evidence Accuracy:** `0.8333`

### Known Bottlenecks
1. **Sequential Chunk Embedding:** `EmbeddingService.embed_texts` embeds chunks one at a time via `/api/embed`. Large PDFs (100+ pages) will scale linearly with chunk count.
2. **In-Memory BM25 Over All Chunks:** `VectorService.get_all_chunks()` loads chunk texts into memory for BM25 scoring. Suitable for thousands of chunks; at 100k+ chunks, migrate BM25 to SQLite FTS5.

