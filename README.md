# AI Engineering Assistant 2.0

A local-first, privacy-preserving **AI Engineering Research Platform** built with **React + TypeScript**, **Lit Web Components**, **FastAPI**, **SQLite**, **ChromaDB**, and **Ollama** (`llama3.2` + `nomic-embed-text`).

## Key Features
- **AI Chat Interface**: Multi-turn developer chat with Markdown & code block rendering, copy actions, loading/error states, and persistent conversation history.
- **Document Management & Versioning**: Upload `.pdf`, `.txt`, and `.md` files with streaming size checks, SHA-256 deduplication, automatic version tracking (`v1`, `v2`, ...), safe re-indexing (`POST /api/documents/{id}/reindex`), and dual SQLite + ChromaDB deletion.
- **Hybrid Search & Grounded RAG**: Combines dense **ChromaDB** cosine similarity with **BM25** lexical scoring via **Reciprocal Rank Fusion (RRF)**, returning `[Source N]` citations and distinguishing **Grounded in Docs**, **General Knowledge**, and **Insufficient Evidence**.
- **Tool-Using AI Engineering Research Agent**: Controlled iterative agent (`/api/agent/research`) with 5 approved read-only tools (`search_knowledge_base`, `get_document_details`, `retrieve_document_sections`, `compare_document_sections`, `generate_research_report`), Pydantic arg validation, iteration/timeout limits, cancellation, and an observable `<research-progress>` timeline.
- **Lit Web Components**: Reusable Shadow DOM primitives (`<document-status>`, `<source-citation>`, `<research-progress>`) integrated into React with strict TypeScript.
- **Security, Observability & CI**: Versioned `/api/v1/*` routes, `X-Request-ID` timing logs, rate limiting, untrusted-excerpt prompt delimiters, Docker Compose, and GitHub Actions CI.

## Architecture

```mermaid
flowchart LR
    UI["React + TypeScript + Lit Web Components (Vite)"] -->|REST /api & /api/v1| API["FastAPI + Middleware (Request-ID, Rate Limit)"]
    API --> Services["Services (Document, Hybrid RAG, Research Agent, Conversation)"]
    Services --> SQLite[("SQLite (Metadata, Versions & History)")]
    Services --> Chroma[("ChromaDB (Vectors & Chunks)")]
    Services --> Ollama["Ollama (:11434) - llama3.2 & nomic-embed-text"]
```

## Quick Start (Windows 11 PowerShell)

1. **Start Ollama & pull models**:
   ```powershell
   ollama pull llama3.2
   ollama pull nomic-embed-text
   ```
   *(Ensure the Ollama app or `ollama serve` is running on port `11434`.)*
2. **Start Backend**:
   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   Copy-Item .env.example .env
   cd ..
   backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
   ```
3. **Start Frontend**:
   ```powershell
   npm.cmd --prefix frontend install
   npm.cmd --prefix frontend run dev
   ```
   Open `http://localhost:5173`.

### Optional Docker Compose
```powershell
docker compose up --build
```
*(Connects to Ollama on the host via `host.docker.internal:11434` and persists data in the `assistant_data` volume.)*

## Automated Tests & RAG Evaluation
- **Backend (`27 passed` via Pytest, mocked Ollama)**:
  ```powershell
  backend\.venv\Scripts\python.exe -m pytest backend\tests -c backend\pyproject.toml --rootdir=backend -v
  ```
- **RAG Retrieval Evaluation (32-question benchmark)**:
  ```powershell
  backend\.venv\Scripts\python.exe backend\evals\rag_eval.py
  ```
- **Frontend (`5 passed` via Vitest — React + Lit Web Components)**:
  ```powershell
  npm.cmd --prefix frontend test
  ```

## Documentation
Start with [`docs/LEARNING_ORDER.md`](docs/LEARNING_ORDER.md) and [`docs/GLOSSARY.md`](docs/GLOSSARY.md) for a progressive, beginner-friendly walkthrough of the entire codebase, architecture, API, security, and interview prep.
