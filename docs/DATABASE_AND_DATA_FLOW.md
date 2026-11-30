# Database and Data Flow

## 1. Relational Schema (SQLite via SQLAlchemy)

Defined in `backend/app/models/document.py` and `backend/app/models/conversation.py`:

### `documents` Table
| Column | Type | Constraints | Purpose |
| :--- | :--- | :--- | :--- |
| `id` | `String(36)` | Primary Key (UUID) | Unique document identifier |
| `filename` | `String(255)` | Not Null | Original sanitized filename |
| `file_type` | `String(16)` | Not Null | `pdf`, `txt`, `md`, or `markdown` |
| `file_size_bytes` | `Integer` | Not Null | Raw file size in bytes |
| `file_hash` | `String(64)` | Unique, Indexed | SHA-256 hash for deduplication |
| `chunk_count` | `Integer` | Default `0` | Number of indexed chunks |
| `status` | `String(32)` | Default `processing` | `processing`, `indexed`, or `failed` |
| `error_message` | `Text` | Nullable | Explicit error reason if ingestion failed |
| `created_at` | `DateTime(tz)` | Not Null | UTC creation timestamp |

### `conversations` & `messages` Tables
- `conversations`: `id`, `title`, `created_at`, `updated_at`.
- `messages`: `id`, `conversation_id` (FK -> `conversations.id` `ON DELETE CASCADE`), `role` (`user` | `assistant`), `content`, `sources_json` (serialized `SourceCitation[]`), `answer_mode` (`rag` | `general` | `insufficient_evidence`), `created_at`.

## 2. Vector Schema (ChromaDB)

Managed in `backend/app/services/vector_service.py` inside collection `engineering_docs` (`hnsw:space: cosine`):
- **ID**: `{document_id}_chunk_{chunk_index}`
- **Document**: Raw chunk text
- **Embedding**: Float vector from `nomic-embed-text`
- **Metadata**: `{ document_id, filename, chunk_index, page_number? }`

## 3. Complete Ingestion & Retrieval Flow

```mermaid
sequenceDiagram
    participant U as User
    participant API as FastAPI /api/documents/upload
    participant DS as DocumentService
    participant SQL as SQLite
    participant OL as Ollama (nomic-embed-text)
    participant CH as ChromaDB

    U->>API: Upload PDF/TXT/MD
    API->>DS: ingest_document(filename, bytes)
    DS->>DS: Validate type/size + SHA-256 hash
    DS->>SQL: Check duplicate hash & create record (status=processing)
    DS->>DS: Extract text & chunk_segments()
    DS->>OL: Generate embeddings per chunk
    DS->>CH: Upsert chunks + embeddings + metadata
    DS->>SQL: Update record (status=indexed, chunk_count)
```

