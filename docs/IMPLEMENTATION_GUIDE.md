# Implementation Guide

## Backend Modules (`backend/app/`)

### Configuration & Logging
- `core/config.py` (`Settings`, `get_settings`): Loads `.env` via `pydantic-settings`, validates limits (`max_file_size_mb`, `chunk_size`, `chunk_overlap`), and ensures local data directories exist.
- `core/logging.py` (`setup_logging`, `get_logger`): Configures consistent stdout logging.

### Ollama Client (`services/ollama_service.py`)
- **Problem solved**: Centralizes all HTTP calls to Ollama and translates network/timeout/HTTP errors into typed exceptions (`OllamaConnectionError`, `OllamaTimeoutError`, `OllamaModelError`).
- **If removed**: Routes would duplicate `httpx` calls and error handling.

### Document Ingestion (`services/document_service.py` + `utils/chunking.py`)
- **Problem solved**: Validates file type/size, computes SHA-256 hash to block duplicates, extracts text (`pypdf` for PDFs, UTF-8/Latin-1 for TXT/MD), chunks with overlap, generates embeddings, and persists metadata in SQLite + vectors in ChromaDB.
- **Failure handling**: Marks failed records in SQLite with `status="failed"` and `error_message` instead of silently ignoring errors.

### Vector Storage & RAG (`services/vector_service.py`, `services/rag_service.py`)
- `VectorService` wraps `chromadb.PersistentClient` with `anonymized_telemetry=False`.
- `RAGService` orchestrates semantic search, prompt construction, and `rag` / `general` / `insufficient_evidence` mode selection.

### Conversation Persistence (`models/conversation.py`, `database/repositories/conversation_repository.py`, `services/conversation_service.py`)
- Stores `Conversation` and `Message` rows in SQLite with `ON DELETE CASCADE` and serialized `sources_json`.

### Research Workflow (`services/research_service.py`)
- Executes 4 explicit, deterministic steps (`Embed Research Question` -> `Search Knowledge Base` -> `Collect Relevant Passages` -> `Synthesize Structured Findings`) and returns `ResearchResponse`.

## Frontend Modules (`frontend/src/`)
- `services/apiClient.ts`: Typed Axios wrapper + `extractApiError`.
- `components/Sidebar.tsx`: Navigation, conversation list, and Ollama health indicator.
- `components/MessageBubble.tsx` & `components/SourceCitations.tsx`: Markdown rendering + expandable citation cards.
- `pages/ChatPage.tsx`, `KnowledgeBasePage.tsx`, `ResearchPage.tsx`, `SettingsPage.tsx`: Dedicated views for each workflow.

