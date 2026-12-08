# AI Agent Architecture

## 1. How the Research Agent Differs from Ordinary RAG
- **Ordinary RAG (`RAGService`):** Single-pass `query -> retrieve -> generate`.
- **Research Agent (`ResearchAgentService` in `backend/app/services/research_agent.py`):** Iterative **Plan → Select Tool → Validate Args → Execute → Observe → Synthesize** loop bounded by `max_iterations` and `timeout_seconds`.

## 2. Approved Tool Registry (`APPROVED_TOOLS`)
The agent can ONLY call these 5 read-only knowledge base tools (no shell, no OS, no arbitrary filesystem access):
1. `search_knowledge_base(query, top_k)` — Hybrid BM25 + vector search.
2. `get_document_details(document_id)` — Reads document metadata & version from SQLite.
3. `retrieve_document_sections(document_id, start_chunk, limit)` — Reads sequential chunks from ChromaDB.
4. `compare_document_sections(doc_id_a, doc_id_b, topic)` — Compares evidence across two documents.
5. `generate_research_report()` — Signals transition to structured report synthesis.

## 3. Safety, Observability & Cancellation
- **Strict Pydantic Validation:** Every tool call's arguments are validated against `SearchKBArgs`, `GetDocDetailsArgs`, `RetrieveSectionsArgs`, or `CompareSectionsArgs`. Unapproved tool names are logged as `status="rejected"` (`test_agent_rejects_unapproved_tool_and_handles_empty_kb`).
- **Observability:** Every iteration appends a `ToolCallLog` (`iteration`, `tool_name`, `arguments`, `status`, `duration_ms`, `result_summary`, `error`) rendered in the UI via `<research-progress>`.
- **Cancellation:** `POST /api/agent/research/{run_id}/cancel` sets an `asyncio.Event` checked at the start of every iteration.

