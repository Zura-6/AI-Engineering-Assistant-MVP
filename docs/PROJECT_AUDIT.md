# Project Audit and Baseline Report (Phase 0)

**Date:** 2026-11-30  
**Baseline Git Commit:** `dc77f24` (`Initial commit: AI Engineering Assistant MVP` on `main`)

---

## 1. Existing Architecture

### Frontend (`frontend/src/`)
- **Entry & Shell**: `main.tsx` -> `App.tsx` (single top-level state container managing tabs `chat | knowledge | research | settings`, conversations, documents, and health).
- **Components**: `Sidebar.tsx`, `MessageBubble.tsx`, `SourceCitations.tsx`, `ChatInput.tsx`.
- **Pages**: `ChatPage.tsx`, `KnowledgeBasePage.tsx`, `ResearchPage.tsx`, `SettingsPage.tsx`.
- **Services & Types**: `services/apiClient.ts` (Axios client + `extractApiError`), `types/api.ts`.
- **Styling**: Single global stylesheet `styles/index.css` with CSS custom properties (dark theme only).

### Backend (`backend/app/`)
- **Entry Point**: `main.py` (`create_app()`, CORS middleware, global exception handler, `lifespan` calling `init_db()`).
- **Core**: `core/config.py` (`pydantic-settings`), `core/logging.py`.
- **API Routes**: `health.py`, `documents.py`, `search.py`, `chat.py`, `research.py`.
- **Services**: `ollama_service.py`, `embedding_service.py`, `document_service.py`, `vector_service.py`, `rag_service.py`, `conversation_service.py`, `research_service.py`.
- **Data Access**: SQLAlchemy 2.0 ORM (`models/document.py`, `models/conversation.py`) + repositories (`document_repository.py`, `conversation_repository.py`) + `VectorService` (ChromaDB `PersistentClient`).

---

## 2. Existing Features (Verified Present)
- `GET /health` & `GET /health/ai` (Ollama reachability + `llama3.2` / `nomic-embed-text` checks).
- Document upload (`.pdf`, `.txt`, `.md`), type/size validation, SHA-256 deduplication, `pypdf` page extraction, overlapping chunking, ChromaDB indexing, and dual SQLite + ChromaDB deletion.
- Semantic search (`POST /api/search`) and RAG chat (`POST /api/chat`) with `rag`, `general`, and `insufficient_evidence` modes + `[Source N]` citations.
- Persistent conversations (`GET/POST/DELETE /api/conversations`).
- Deterministic 4-step `ResearchService` (`POST /api/research`).

---

## 3. Strengths
1. Clean layered backend (`routes` -> `services` -> `repositories` -> `models`).
2. Zero-framework-bloat `OllamaService` using `httpx.AsyncClient` with typed exceptions.
3. Untrusted-context prompt delimiters (`<<<UNTRUSTED_DOCUMENT_EXCERPT>>>`) and no filesystem/shell access for the LLM.
4. Isolated Pytest fixtures (`tmp_path`) and Vitest mocks that run without a live Ollama server.

---

## 4. Weaknesses, Technical Debt & Security Gaps
1. **Frontend State Coupling**: `App.tsx` holds all state and API calls directly (~220 lines) instead of feature-scoped custom hooks (`useChat`, `useDocuments`, `useHealth`).
2. **Retrieval Quality**: Dense vector search only—no hybrid BM25 keyword matching, no passage reranking, no document versioning/re-indexing, and no repeatable RAG evaluation dataset/metrics.
3. **Research Workflow vs. Tool-Using Agent**: `ResearchService` is a fixed 4-step linear script, not a controlled tool-using agent with structured tool schemas, iteration limits, tool-call logging, and cancellation.
4. **No Lit Web Components**: No Web Components / Shadow DOM library exists yet.
5. **Backend Gaps**: No `/api/v1` versioned prefix, no pagination on `/api/documents` or `/api/conversations`, and `upload_document` reads the entire `UploadFile` into memory before checking `max_file_size_bytes`.
6. **Observability & CI**: No request-ID correlation in logs, no API rate limiting, no GitHub Actions CI workflow, and no Docker / Compose deployment configuration.
7. **Git Hygiene**: Root `data/` directory (created when running `uvicorn --app-dir backend` from repo root) is untracked because `.gitignore` only lists `backend/data/`.

---

## 5. Baseline Verification Results (2026-11-30)
- **Backend Pytest**: `18 passed, 1 warning in 1.31s`
- **Frontend Vitest**: `3 passed (1 file)`
- **Frontend Build (`tsc -b && vite build`)**: Passed (verified in `task-227`)

---

## 6. Features That Must Remain Untouched
- Existing `/health`, `/health/ai`, `/api/*` REST contracts (preserve backwards compatibility even when adding `/api/v1` aliases).
- Local-first Ollama integration (`llama3.2`, `nomic-embed-text`) with zero paid API dependencies.
- SQLite + ChromaDB local persistence without requiring Docker for basic local execution.

