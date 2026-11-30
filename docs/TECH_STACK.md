# Technology Stack

| Layer | Technology | Why Selected | Alternatives Considered | Trade-offs |
| :--- | :--- | :--- | :--- | :--- |
| **Frontend UI** | React 18 + TypeScript + Vite | Industry standard, strong static typing, fast HMR, clean component model | Next.js, Vue, Svelte | Client-side SPA avoids SSR complexity when paired with FastAPI |
| **HTTP Client** | Axios | Clean interceptors, structured error handling, upload progress support | Native `fetch` | Small dependency (~13KB) vs slightly more boilerplate with `fetch` |
| **Markdown** | `react-markdown` + `remark-gfm` | Safe React rendering without `dangerouslySetInnerHTML`, GFM tables/code | `marked` + DOMPurify | Slightly larger bundle, much safer against XSS |
| **Backend API** | Python 3.12 + FastAPI | Async-ready, automatic OpenAPI docs, Pydantic v2 validation | Flask, Django, Express | FastAPI is ideal for AI/ML Python ecosystem + typed REST APIs |
| **ORM / Relational DB** | SQLAlchemy 2.0 + SQLite | Zero-config local file DB, clean repository pattern, easy migration to Postgres | Raw `sqlite3`, PostgreSQL | SQLite is single-writer; great for local MVP, swap URL for Postgres later |
| **Vector Database** | ChromaDB (persistent local) | Embedded local persistence, simple Python API, metadata filtering | FAISS, Qdrant, pgvector | FAISS lacks built-in metadata filtering; Qdrant requires separate server |
| **Local LLM & Embeddings** | Ollama (`llama3.2` + `nomic-embed-text`) | Free, private, local REST API, easy model management | OpenAI API, llama.cpp, HuggingFace Transformers | Requires local RAM/CPU/GPU and Ollama running locally |
| **PDF Extraction** | `pypdf` | Lightweight pure-Python PDF text extraction per page | `pdfplumber`, `PyMuPDF` | `pypdf` struggles with scanned/OCR PDFs, but has zero native binary headaches |
| **Testing** | Pytest + Vitest + React Testing Library | Fast, standard unit/integration testing with easy mocking | `unittest`, Jest | Vitest shares Vite config natively |

