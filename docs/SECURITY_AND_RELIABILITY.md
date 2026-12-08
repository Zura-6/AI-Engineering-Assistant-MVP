# Security and Reliability

## 1. File Upload Security (`backend/app/api/routes/documents.py` & `document_service.py`)
- **Streaming Size Enforcement:** `upload_document` reads uploads in 64KB chunks and aborts immediately if `total_bytes > max_file_size_bytes` before buffering large files in memory.
- **Extension & Content Checks:** Only `.pdf`, `.txt`, `.md`, `.markdown` are accepted; empty files are rejected (`400`).
- **Path Traversal Sanitization:** `Path(filename).name` strips directory prefixes like `../../etc/passwd.txt` -> `passwd.txt` (verified in `test_security.py`).

## 2. Prompt Injection Defense & Honest Limitations
- Retrieved chunks are wrapped in `<<<UNTRUSTED_DOCUMENT_EXCERPT>>> ... <<<END_EXCERPT>>>` delimiters with explicit system instructions to treat them strictly as data.
- **Honest Limitation:** Prompt delimiters reduce risk but do **not** guarantee 100% immunity against adversarial prompt injection. Our real security boundary is architectural: the LLM and Research Agent have **zero** shell, OS, or arbitrary filesystem access.

## 3. Observability, Rate Limiting & Timeouts
- `RequestContextMiddleware` (`backend/app/core/middleware.py`) attaches `X-Request-ID` and logs method, path, status, and `duration_ms` without logging sensitive bodies.
- `RateLimitMiddleware` limits `/api/*` traffic to `120 req/min` per IP (`429`).
- `OllamaService` enforces `OLLAMA_TIMEOUT_SECONDS` (`120s`) and maps connection/timeout/model failures to HTTP `503` / `504` / `502`.

