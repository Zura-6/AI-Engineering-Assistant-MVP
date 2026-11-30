# Setup and Deployment (Windows 11 PowerShell)

## Prerequisites
- **Python 3.12**
- **Node.js 20+** (includes `npm.cmd`)
- **Ollama** for local LLM inference (`https://ollama.com/download`)

## 1. Install Ollama & Models
```powershell
ollama serve
ollama pull llama3.2
ollama pull nomic-embed-text
```

## 2. Backend Setup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
*(If PowerShell blocks `.ps1` activation scripts, run `.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload` directly.)*

## 3. Frontend Setup
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```
Open `http://localhost:5173` in your browser. Vite proxies `/api/*` and `/health*` to `http://127.0.0.1:8000`.

## 4. Environment Variables (`backend/.env`)
- `DATABASE_URL`: SQLite path (default `sqlite:///./data/assistant.db`)
- `CHROMA_PERSIST_DIR`: ChromaDB directory (default `./data/chroma`)
- `OLLAMA_BASE_URL`: Ollama API URL (default `http://localhost:11434`)
- `OLLAMA_CHAT_MODEL`: Chat model (default `llama3.2`)
- `OLLAMA_EMBED_MODEL`: Embedding model (default `nomic-embed-text`)
- `MAX_FILE_SIZE_MB`: Upload size limit (default `10`)
- `CHUNK_SIZE` / `CHUNK_OVERLAP`: Text chunking parameters (defaults `800` / `150`)

## Troubleshooting
- **`npm.ps1 cannot be loaded` on Windows**: Use `npm.cmd` instead of `npm`.
- **`Ollama Degraded / Offline` in UI**: Ensure `ollama serve` is running and both `llama3.2` and `nomic-embed-text` are pulled.
- **ChromaDB wheel build error on Python 3.12**: Use `chromadb>=1.0.0` (already updated in `backend/requirements.txt`) so prebuilt wheels are installed without requiring Visual C++ Build Tools.

