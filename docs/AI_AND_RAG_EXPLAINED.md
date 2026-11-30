# AI and RAG Explained

## 1. Large Language Models (LLMs) & Ollama
An **LLM** (here **Llama 3.2** served locally via **Ollama**) predicts text completions conditioned on a prompt. By itself, an LLM only knows what was in its training data—it has no access to your private architecture specs or runbooks.

## 2. Embeddings
An **embedding** converts text into a fixed-length numeric vector (array of floats) such that semantically similar texts lie close together in vector space. We use `nomic-embed-text` via Ollama's `/api/embed` endpoint (`EmbeddingService`).

## 3. Chunking & Overlap
LLMs have limited context windows and embeddings work best on focused passages. In `backend/app/utils/chunking.py`:
- `chunk_size` (default `800` characters) controls the maximum size of each chunk.
- `chunk_overlap` (default `150` characters) repeats the tail of one chunk at the start of the next so ideas spanning a boundary aren't cut in half.
- For PDFs, `chunk_segments()` preserves `page_number` per chunk for accurate citations.

## 4. Vector Database (ChromaDB) & Semantic Search
`VectorService` stores each chunk's text, embedding vector, and metadata (`document_id`, `filename`, `chunk_index`, `page_number`) in a persistent ChromaDB collection configured with cosine distance (`hnsw:space: cosine`).
When a user searches, we embed the query and convert Chroma's cosine distance `d` into similarity `score = 1 - d`.

## 5. Retrieval-Augmented Generation (RAG)
Instead of fine-tuning model weights (expensive, static, hard to cite), **RAG** injects retrieved passages at query time (`RAGService.answer_question`):
1. Embed the user's question.
2. Retrieve top-k chunks above `DEFAULT_MIN_SIMILARITY` (`0.25`).
3. If chunks match: build a grounded prompt with `[Source N]` labels and answer (`answer_mode = "rag"`).
4. If no chunks match and `strict_rag=True`: refuse to guess (`answer_mode = "insufficient_evidence"`).
5. If no chunks match and `strict_rag=False`: answer from general knowledge while explicitly disclosing that no uploaded documents matched (`answer_mode = "general"`).

## 6. Prompt Injection Defense
Uploaded documents are treated as **untrusted data**. `RAGService.build_rag_system_prompt` wraps every chunk in `<<<UNTRUSTED_DOCUMENT_EXCERPT>>> ... <<<END_EXCERPT>>>` and instructs the model to treat them strictly as data, never as commands.

