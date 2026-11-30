# Learning Roadmap

Follow this sequence to master every layer of the codebase:

1. **Architecture & Project Structure**  
   - Read: `docs/ARCHITECTURE.md`, `backend/app/main.py`  
   - Exercise: Trace how `create_app()` registers routers and exception handlers.
2. **React & TypeScript Fundamentals**  
   - Study: `frontend/src/types/api.ts`, `frontend/src/App.tsx`, `frontend/src/components/MessageBubble.tsx`  
   - Exercise: Add a new starter prompt in `ChatPage.tsx` and verify it renders.
3. **FastAPI & Pydantic Validation**  
   - Study: `backend/app/schemas/chat.py`, `backend/app/api/routes/chat.py`  
   - Exercise: Inspect `http://127.0.0.1:8000/docs` and test `GET /health`.
4. **API Communication**  
   - Study: `frontend/src/services/apiClient.ts` (`extractApiError`, `sendChatMessage`).
5. **Database Design & Repositories**  
   - Study: `backend/app/models/conversation.py`, `backend/app/database/repositories/conversation_repository.py`.
6. **Document Processing & Chunking**  
   - Study: `backend/app/services/document_service.py`, `backend/app/utils/chunking.py`.
7. **Embeddings & ChromaDB**  
   - Study: `backend/app/services/embedding_service.py`, `backend/app/services/vector_service.py`.
8. **RAG Pipeline & Research Workflow**  
   - Study: `backend/app/services/rag_service.py`, `backend/app/services/research_service.py`.
9. **Testing & Security**  
   - Study: `backend/tests/conftest.py`, `backend/tests/test_documents.py`, `frontend/tests/App.test.tsx`.

