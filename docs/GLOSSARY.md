# Glossary of Technical Terms

- **BM25 (Best Matching 25):** A classic keyword-ranking formula that scores documents higher when rare query words appear frequently in a short passage.
- **ChromaDB:** A local vector database that stores text chunks alongside their numeric embeddings for fast similarity search.
- **Chunking:** Splitting a long document into smaller overlapping windows (e.g., 800 characters with 150-character overlap) so embeddings and LLM prompts stay focused.
- **Custom Element:** A browser-standard HTML tag you define yourself (like `<document-status>`) using JavaScript/TypeScript and Lit.
- **Embedding:** A list of numbers (vector) representing the meaning of a piece of text so similar concepts sit close together mathematically.
- **FastAPI:** A modern Python web framework that validates HTTP requests with Pydantic and generates Swagger docs automatically.
- **MRR (Mean Reciprocal Rank):** An evaluation metric measuring how high up in the search results the first correct document appears (`1/rank`).
- **Ollama:** A local runtime that runs open-weight LLMs (`llama3.2`) and embedding models (`nomic-embed-text`) on your own machine.
- **Prompt Injection:** An attack where untrusted text inside a document tries to trick the LLM into ignoring its system instructions.
- **RAG (Retrieval-Augmented Generation):** Finding relevant passages from your documents first and giving them to the LLM so it answers with facts and citations instead of guessing.
- **RRF (Reciprocal Rank Fusion):** A simple formula (`1 / (60 + rank)`) for combining rankings from multiple search methods (here: semantic vector search + BM25 keyword search).
- **Shadow DOM:** A browser feature used by Lit Web Components that isolates a component's internal CSS from the rest of the page.

