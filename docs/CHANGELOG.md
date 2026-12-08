# Changelog

## [2.0.0] - 2026-11-30 — AI Engineering Platform Upgrade
- **Phase 0:** Repository audit (`docs/PROJECT_AUDIT.md`), `v1.0-mvp` Git tag checkpoint, `.gitignore` updated for root `data/`.
- **Phase 1:** Strict TypeScript (`noUncheckedIndexedAccess`, `noImplicitReturns`), extracted `useHealth`, `useDocuments`, `useChat` hooks and `utils/format.ts`.
- **Phase 2:** Hybrid BM25 + ChromaDB Reciprocal Rank Fusion (`utils/hybrid_search.py`), document versioning (`version` column + `POST /api/documents/{id}/reindex`), and 32-question repeatable RAG evaluation (`backend/evals/rag_eval.py`).
- **Phase 3:** Controlled tool-using `ResearchAgentService` (`/api/agent/research`, `/api/agent/research/{run_id}`, `/cancel`) with 5 approved tools, Pydantic validation, iteration/timeout bounds, and `ToolCallLog`.
- **Phase 4:** Lit Web Components library (`<document-status>`, `<source-citation>`, `<research-progress>`) with Shadow DOM, TypeScript JSX types, and Vitest tests.
- **Phase 5 & 6:** `/api/v1/*` versioned route aliases, pagination on `GET /api/documents`, 64KB chunked upload size enforcement, `RequestContextMiddleware` (`X-Request-ID`), and `RateLimitMiddleware`.
- **Phase 7, 8 & 9:** GitHub Actions CI (`.github/workflows/ci.yml`), Research Agent timeline + Copy Report UI, Dockerfiles + `docker-compose.yml`, and 20+ educational docs.
- **Verification:** `27 passed` backend Pytest, `5 passed` frontend Vitest, `tsc -b && vite build` succeeded.

## [1.0.0] - 2026-11-30 — Initial MVP (`dc77f24`)
- FastAPI + React + SQLite + ChromaDB + Ollama (`llama3.2` & `nomic-embed-text`) MVP with 18 backend tests and 3 frontend tests.

