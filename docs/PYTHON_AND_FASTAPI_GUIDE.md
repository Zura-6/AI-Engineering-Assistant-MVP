# Python and FastAPI Guide

This guide walks through the Python 3.12 + FastAPI patterns used in `backend/app/`.

## 1. Type Hints & Pydantic (`backend/app/schemas/`)
- **What is it?** Python type hints (`str`, `int | None`, `list[SourceCitation]`) document data types; **Pydantic** enforces them at runtime on every HTTP request and response.
- **In this project:** `SearchRequest` (`backend/app/schemas/search.py`) validates `query` (`min_length=1, max_length=2000`) and `top_k` (`1..20`) automatically, returning `422 Unprocessable Entity` on invalid input.

## 2. `async` and `await` (`backend/app/services/ollama_service.py`)
- **Why we need it:** Calling Ollama over HTTP takes hundreds of milliseconds to several seconds. Using `async def` with `httpx.AsyncClient` lets FastAPI handle other requests concurrently while waiting on Ollama.

## 3. Dependency Injection (`Depends`)
- **How it works:** Routes like `upload_document` (`backend/app/api/routes/documents.py`) declare `db: Session = Depends(get_db)` and `service: DocumentService = Depends(get_document_service)`.
- **Why it matters:** In tests (`backend/tests/conftest.py`), `app.dependency_overrides[get_db]` swaps the production SQLite DB for an isolated temporary DB in `tmp_path` without changing a single line of route code.

## 4. SQLAlchemy 2.0 & Repository Pattern
- ORM models (`models/document.py`, `models/conversation.py`) map Python classes to SQLite tables.
- Repositories (`database/repositories/`) isolate SQL queries from business logic (`services/`).

