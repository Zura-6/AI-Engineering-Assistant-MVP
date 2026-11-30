# Design Decisions

## 1. Layered Backend Architecture (`routes` -> `services` -> `repositories`)
- **Chosen:** Thin FastAPI route handlers delegating business logic to `services/` and persistence to `database/repositories/`.
- **Why:** Keeps HTTP concerns (status codes, request parsing) separate from domain logic (RAG, chunking, vector search) and SQL queries. Makes unit testing services with mocks straightforward.
- **Alternatives:** Putting SQLAlchemy queries and Chroma calls directly in route handlers. Rejected because it creates untestable monoliths.
- **Trade-off:** Slightly more files and boilerplate, repaid in clarity and maintainability.

## 2. Direct `httpx` Client for Ollama vs LangChain
- **Chosen:** Custom `OllamaService` using `httpx.AsyncClient` against Ollama's REST API (`/api/tags`, `/api/chat`, `/api/embed`).
- **Why:** Zero hidden abstractions. Every prompt, timeout, HTTP status, and embedding payload is explicit and easy for a developer to read and debug.
- **Alternatives:** LangChain or LlamaIndex. Rejected to avoid framework bloat and opaque prompt templates.
- **Trade-off:** We write our own chunker and RAG prompt builder (~100 lines), which is actually a learning advantage.

## 3. SQLite + ChromaDB Dual Storage
- **Chosen:** SQLite for relational entities (documents, conversations, messages) and ChromaDB for vector embeddings + chunk text.
- **Why:** Each database does what it is best at. SQLite handles foreign keys, ordering, and deduplication hashes; ChromaDB handles cosine-distance vector search.
- **Alternative:** Storing embeddings as JSON blobs in SQLite or using Postgres + `pgvector`. Rejected for MVP simplicity and local Windows 11 setup without Docker.
- **Trade-off:** Document deletion must clean up both SQLite and ChromaDB consistently.

## 4. SHA-256 Content Hashing for Duplicate Prevention
- **Chosen:** Compute a SHA-256 hash of uploaded file bytes before extraction/embedding.
- **Why:** Prevents accidental re-ingestion of identical files, saving embedding time and avoiding duplicate chunks in retrieval results.
- **Alternative:** Filename-only uniqueness. Rejected because two different versions of `architecture.pdf` might share a filename, while renamed copies share content.

