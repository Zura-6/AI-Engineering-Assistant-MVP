# Deployment and Setup

## 1. Local Windows 11 Development (No Docker Required)
1. **Ollama**: `ollama pull llama3.2` and `ollama pull nomic-embed-text` (ensure Ollama is running on `:11434`).
2. **Backend**:
   ```powershell
   backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
   ```
3. **Frontend**:
   ```powershell
   npm.cmd --prefix frontend run dev
   ```

## 2. Docker Compose Deployment (`docker-compose.yml`)
- **Backend** (`backend/Dockerfile`): Python 3.12-slim + Uvicorn on `127.0.0.1:8000`, persisting SQLite & ChromaDB in the `assistant_data` volume (`/app/data`).
- **Frontend** (`frontend/Dockerfile`): Multi-stage Node 22 build served by Nginx on `127.0.0.1:3000`.
- **Ollama Security:** `OLLAMA_BASE_URL=http://host.docker.internal:11434` connects to host Ollama without exposing port `11434` publicly.
- **Note:** Docker build was not executed in this local session because Docker Desktop was not invoked; verify with `docker compose up --build` in an environment with Docker installed.

