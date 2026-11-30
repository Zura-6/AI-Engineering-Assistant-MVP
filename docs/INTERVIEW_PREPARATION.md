# Interview Preparation Guide

## Beginner Questions
1. **Why did we choose FastAPI + React + SQLite + ChromaDB + Ollama?**  
   FastAPI gives typed, async REST APIs with automatic OpenAPI docs; React + TypeScript provides a modular UI; SQLite handles relational metadata with zero setup; ChromaDB handles vector similarity search; Ollama runs `llama3.2` and `nomic-embed-text` locally with zero API cost.
2. **Why use RAG instead of fine-tuning?**  
   Fine-tuning bakes static knowledge into weights, is expensive, and cannot easily cite exact source files or delete outdated docs. RAG retrieves fresh chunks at query time and provides verifiable `[Source N]` citations.
3. **Why do we chunk documents with overlap?**  
   Embeddings and LLM context windows work best on focused passages (~800 chars). Overlap (150 chars) prevents sentences or concepts at chunk boundaries from being split in half.

## Intermediate Questions
4. **How does semantic search work in this codebase?**  
   `EmbeddingService` converts the query into a vector via `nomic-embed-text`, and `VectorService.query_similar` searches ChromaDB using cosine distance, converting `distance` into `score = 1 - distance`.
5. **How do we prevent duplicate document uploads?**  
   `DocumentService.compute_hash` computes a SHA-256 digest of the raw file bytes and checks `documents.file_hash` (unique index in SQLite), returning `409 Conflict` if an indexed copy already exists.
6. **How does the app handle missing evidence or offline Ollama?**  
   `RAGService` filters chunks by `DEFAULT_MIN_SIMILARITY` (0.25). In `strict_rag` mode, empty results return `answer_mode="insufficient_evidence"` without calling the LLM. If Ollama is unreachable, `OllamaService` raises `OllamaConnectionError` mapped to HTTP `503`.

## Advanced Questions
7. **How do we defend against prompt injection in uploaded documents?**  
   `RAGService.build_rag_system_prompt` wraps every retrieved chunk in `<<<UNTRUSTED_DOCUMENT_EXCERPT>>>` delimiters and explicitly instructs the LLM to treat excerpts strictly as data, never as commands. The LLM has zero filesystem or tool execution access.
8. **How would you scale this for thousands of users?**  
   Replace SQLite with PostgreSQL, run ChromaDB as a dedicated service (or Qdrant/pgvector) with tenant/user metadata filtering, move document ingestion to a Celery/Redis worker queue, and stream LLM tokens via Server-Sent Events behind an authenticated API gateway.

