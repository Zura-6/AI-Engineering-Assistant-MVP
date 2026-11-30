# Testing Guide

## Strategy

Automated tests run **without requiring a live Ollama server** by monkeypatching `OllamaService` methods (`list_models`, `generate_embedding`, `generate_chat`) and using isolated temporary SQLite + ChromaDB directories per test (`tmp_path`).

## How to Run Tests (Windows 11 PowerShell)

### Backend (Pytest)
```powershell
backend\.venv\Scripts\python.exe -m pytest backend\tests -c backend\pyproject.toml --rootdir=backend -v
```

### Frontend (Vitest + React Testing Library)
```powershell
npm.cmd --prefix frontend test
```

## Executed Tests & Results

### Backend (`18 passed` via Pytest)
- `backend/tests/test_health.py`:
  - `GET /health` returns 200 OK.
  - `GET /health/ai` reports `ok` when models exist and `degraded` when Ollama is unreachable.
- `backend/tests/test_chunking.py`:
  - Overlapping chunk generation, empty input handling, invalid overlap rejection, PDF page number preservation.
- `backend/tests/test_documents.py`:
  - Rejects unsupported extension (`400`), empty file (`400`), oversized file (`400`).
  - Uploads Markdown, prevents duplicate SHA-256 (`409`), lists documents, deletes from SQLite & ChromaDB.
  - Extracts PDF segments and marks failed ingestion (`422` + `status="failed"`) when Ollama is offline.
- `backend/tests/test_rag_and_chat.py`:
  - Semantic search (`POST /api/search`), RAG chat with citations (`answer_mode="rag"`), strict RAG insufficient evidence (`answer_mode="insufficient_evidence"`), conversation persistence & deletion, and `503` on Ollama connection error.
- `backend/tests/test_research.py`:
  - Empty KB returns `insufficient_evidence` with Step 4 skipped; populated KB returns structured summary, key findings, gaps, and citations.

### Frontend (`3 passed` via Vitest)
- `frontend/tests/App.test.tsx`:
  - Welcome screen, sending a chat message, rendering `Grounded in Docs` badge and expandable source citations.
  - Error banner display when chat request fails.
  - Navigating to Knowledge Base and uploading a file.

## Planned Manual End-to-End Tests (Requires Live Ollama)
1. Start Ollama (`ollama serve`), pull `llama3.2` and `nomic-embed-text`.
2. Start backend + frontend, verify `/health/ai` shows `ok` in Settings.
3. Upload a multi-page engineering PDF and ask a question citing a specific page.
4. Run the Research Workflow on the uploaded PDF and verify citations match real page numbers.

