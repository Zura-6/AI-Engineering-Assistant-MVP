# System Architecture

## Architectural Style

The **AI Engineering Assistant** uses a **modular, layered client-server architecture**:

1. **Presentation Layer (`frontend/`)**: React 18 + TypeScript SPA built with Vite. Communicates exclusively with FastAPI via REST (`/health`, `/api/*`).
2. **API / Transport Layer (`backend/app/api/routes/`)**: Thin FastAPI routers handling request validation (Pydantic), dependency injection, and HTTP status mapping.
3. **Service / Business Logic Layer (`backend/app/services/`)**: Framework-agnostic services (`OllamaService`, `EmbeddingService`, `DocumentService`, `VectorService`, `RAGService`, `ConversationService`, `ResearchService`).
4. **Persistence Layer (`backend/app/database/` & `backend/app/models/`)**:
   - **SQLite + SQLAlchemy 2.0**: Stores `documents`, `conversations`, and `messages`.
   - **ChromaDB**: Stores chunk text, embeddings, and citation metadata (`document_id`, `filename`, `chunk_index`, `page_number`).
5. **Local Inference Layer (Ollama)**: Runs locally on `http://localhost:11434` serving `llama3.2` (chat) and `nomic-embed-text` (embeddings).

## Architecture Diagram

```mermaid
flowchart LR
    User["Developer Browser (React + TS)"] -->|REST JSON / Multipart| API["FastAPI Routers (/api/*)"]
    API --> DocSvc["DocumentService"]
    API --> RAGSvc["RAGService"]
    API --> ConvoSvc["ConversationService"]
    API --> ResSvc["ResearchService"]

    DocSvc --> SQLite[("SQLite (documents)")]
    DocSvc --> EmbedSvc["EmbeddingService"]
    DocSvc --> VecSvc["VectorService"]

    ConvoSvc --> SQLite2[("SQLite (conversations, messages)")]
    ConvoSvc --> RAGSvc

    RAGSvc --> EmbedSvc
    RAGSvc --> VecSvc
    RAGSvc --> OllamaSvc["OllamaService (httpx)"]

    ResSvc --> EmbedSvc
    ResSvc --> VecSvc
    ResSvc --> OllamaSvc

    VecSvc --> Chroma[("ChromaDB (vectors & chunks)")]
    EmbedSvc --> OllamaSvc
    OllamaSvc -->|HTTP :11434| Ollama["Local Ollama (llama3.2, nomic-embed-text)"]
```

## Request & Response Lifecycle (RAG Chat)

1. Frontend sends `POST /api/chat` with `message`, optional `conversation_id`, `use_rag`, `strict_rag`, and `top_k`.
2. `ConversationService` loads (or creates) the conversation and recent message history from SQLite, then persists the user message.
3. `RAGService` embeds the question via `EmbeddingService` -> `OllamaService` (`/api/embed`).
4. `VectorService` queries ChromaDB for top-k cosine-similar chunks above `min_score`.
5. `RAGService` constructs a grounded system prompt wrapping retrieved chunks in `<<<UNTRUSTED_DOCUMENT_EXCERPT>>>` delimiters and sends it to `OllamaService` (`/api/chat`).
6. `ConversationService` saves the assistant response + serialized `SourceCitation` list + `answer_mode` (`rag`, `general`, or `insufficient_evidence`) to SQLite and returns the structured JSON response.

