# API Documentation

Base URL (local development): `http://127.0.0.1:8000`  
Interactive Swagger UI: `http://127.0.0.1:8000/docs`

---

## Health Endpoints

### `GET /health`
Verifies that the FastAPI server is running.
- **200 OK**:
```json
{
  "status": "ok",
  "app_name": "AI Engineering Assistant",
  "environment": "development"
}
```

### `GET /health/ai`
Checks Ollama reachability and whether `llama3.2` and `nomic-embed-text` are installed.
- **200 OK**:
```json
{
  "status": "ok",
  "ollama_reachable": true,
  "ollama_base_url": "http://localhost:11434",
  "chat_model": "llama3.2",
  "chat_model_available": true,
  "embed_model": "nomic-embed-text",
  "embed_model_available": true,
  "available_models": ["llama3.2:latest", "nomic-embed-text:latest"],
  "message": "Ollama is reachable and all required models are available."
}
```
If Ollama is offline, `status` is `"degraded"` and `ollama_reachable` is `false`.

---

## Document Management

### `POST /api/documents/upload`
Uploads and indexes a `.pdf`, `.txt`, or `.md` file (`multipart/form-data`, field name `file`).
- **201 Created**: Returns `{ "document": {...}, "message": "..." }`.
- **400 Bad Request**: Unsupported extension, empty file, or exceeds `MAX_FILE_SIZE_MB`.
- **409 Conflict**: Identical SHA-256 content hash already indexed.
- **422 Unprocessable Entity**: Extraction or embedding failed (record is saved with `status: "failed"`).

### `GET /api/documents`
Lists all uploaded documents ordered by newest first.

### `DELETE /api/documents/{document_id}`
Deletes a document's vectors from ChromaDB and metadata from SQLite. Returns `404` if not found.

---

## Semantic Search

### `POST /api/search`
Request:
```json
{
  "query": "HTTP client timeout policy",
  "top_k": 5,
  "min_score": 0.0,
  "document_id": null
}
```
Response (`200 OK`): Returns `query`, `results` (list of `SourceCitation`), `total_results`, and `message`.

---

## Chat & Conversations

### `POST /api/chat`
Request:
```json
{
  "message": "What retry policy should we use?",
  "conversation_id": null,
  "use_rag": true,
  "strict_rag": false,
  "top_k": 5
}
```
Response (`200 OK`): Returns `conversation_id`, `conversation_title`, `user_message`, and `assistant_message` (including `sources` and `answer_mode`: `"rag" | "general" | "insufficient_evidence"`).
- **503 Service Unavailable**: Ollama unreachable.
- **504 Gateway Timeout**: Ollama request timed out.

### `GET /api/conversations`
Lists all conversations sorted by `updated_at` descending.

### `POST /api/conversations`
Creates a new conversation (`{ "title": "New Conversation" }`).

### `GET /api/conversations/{conversation_id}`
Returns conversation metadata and ordered `messages`.

### `DELETE /api/conversations/{conversation_id}`
Deletes the conversation and cascades to all messages.

---

## Engineering Research Workflow

### `POST /api/research`
Executes the 4-step deterministic research pipeline (`Embed -> Search -> Collect -> Synthesize`).
Request:
```json
{
  "question": "How does token expiration work?",
  "top_k": 6,
  "min_score": 0.2
}
```
Response (`200 OK`): Returns `question`, `status` (`"completed"` or `"insufficient_evidence"`), `steps`, `summary`, `key_findings`, `gaps_and_limitations`, and `sources`.

