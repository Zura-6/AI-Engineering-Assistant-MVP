# AI Engineering Assistant

A local-first, privacy-preserving **AI Engineering Assistant** built with **React + TypeScript**, **FastAPI**, **SQLite**, **ChromaDB**, and **Ollama** (`llama3.2` + `nomic-embed-text`).

## Key Features
- **AI Chat Interface**: Multi-turn developer chat with Markdown & code block rendering, loading/error states, and persistent conversation history.
- **Document Management**: Upload `.pdf`, `.txt`, and `.md` files with type/size validation, SHA-256 deduplication, configurable overlapping chunking, and clean deletion across SQLite & ChromaDB.
- **Semantic Search & RAG**: Vector retrieval via ChromaDB with `[Source N]` citations, similarity scores, and explicit distinction between **Grounded in Docs**, **General Knowledge**, and **Insufficient Evidence**.
- **Engineering Research Assistant Workflow**: Deterministic 4-step pipeline (`Embed -> Search -> Collect -> Synthesize`) producing structured summaries, key findings, gaps, and citations.

## Architecture

```mermaid
flowchart LR
    UI["React + TypeScript (Vite)"] -->|REST| API["FastAPI Backend"]
    API --> Services["Services (Document, RAG, Research, Conversation)"]
    Services --> SQLite[("SQLite (Metadata & History)")]
    Services --> Chroma[("ChromaDB (Vectors & Chunks)")]
    Services --> Ollama["Ollama (:11434) - llama3.2 & nomic-embed-text"]
```

## Quick Start (Windows 11 PowerShell)

1. **Start Ollama & pull models**:
   ```powershell
   ollama serve
   ollama pull llama3.2
   ollama pull nomic-embed-text
   ```
2. **Start Backend**:
   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   Copy-Item .env.example .env
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```
3. **Start Frontend**:
   ```powershell
   cd frontend
   npm.cmd install
   npm.cmd run dev
   ```
   Open `http://localhost:5173`.

## Running Automated Tests
- **Backend (Pytest)**:
  ```powershell
  backend\.venv\Scripts\python.exe -m pytest backend\tests -c backend\pyproject.toml --rootdir=backend -v
  ```
- **Frontend (Vitest)**:
  ```powershell
  npm.cmd --prefix frontend test
  ```

## Documentation
See the [`docs/`](docs/PROJECT_OVERVIEW.md) folder for full architecture, API reference, RAG deep-dive, design decisions, interview prep, and a codebase learning roadmap.

