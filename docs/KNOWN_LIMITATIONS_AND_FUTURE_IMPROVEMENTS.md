# Known Limitations and Future Improvements

## Current Limitations
1. **Scanned PDFs (No OCR)**: `pypdf` extracts embedded text streams only; image-only scanned PDFs fail with a clear error message.
2. **Synchronous Embedding Loop**: `EmbeddingService.embed_texts` embeds chunks sequentially; large PDFs (100+ pages) take longer to ingest.
3. **Single-User Local Auth**: No user authentication or multi-tenant isolation; intended as a local single-developer MVP.
4. **Non-Streaming Chat**: `OllamaService.generate_chat` uses `stream: false`, so the user waits for the full response before seeing tokens.
5. **Semantic-Only Retrieval**: Uses dense vector similarity without hybrid BM25 keyword matching, which can miss exact error codes or part numbers.

## Future Improvements
- **Streaming Responses (SSE)**: Stream tokens from Ollama `/api/chat` to React for lower perceived latency.
- **Hybrid Search + Reranking**: Combine ChromaDB vector similarity with BM25 lexical search and a cross-encoder reranker.
- **Background Ingestion Queue**: Process large document uploads asynchronously with polling or WebSocket progress updates.
- **OCR Support**: Integrate Tesseract or `pdfplumber` fallback for scanned engineering drawings/PDFs.
- **Production Scaling**: Swap SQLite for PostgreSQL, run ChromaDB in client-server mode (or Qdrant), and add JWT authentication.

