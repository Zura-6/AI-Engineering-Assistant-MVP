# TypeScript and React Guide

This guide teaches TypeScript and React using real code from `frontend/src/`.

## 1. JavaScript vs TypeScript
- **What is it?** TypeScript adds compile-time static types on top of JavaScript.
- **Why we need it:** Prevents runtime bugs like reading `doc.chunkCount` when the backend actually sends `doc.chunk_count`, or passing `undefined` into a component expecting a string.
- **In this project:** `frontend/tsconfig.json` enables `"strict": true`, `"noUncheckedIndexedAccess": true`, and `"noImplicitReturns": true`.

## 2. Interfaces, Type Aliases, and Union Types (`frontend/src/types/api.ts`)
- **Union Type:** `export type AnswerMode = "rag" | "general" | "insufficient_evidence";` restricts `answer_mode` to three exact string literals.
- **Interface:** `SourceCitation` defines the exact shape returned by FastAPI's Pydantic `SourceCitation` model.
- **Optional & Nullable Properties:** `page_number: number | null` explicitly forces components (`SourceCitations.tsx`) to handle `null` when a document is TXT/Markdown rather than PDF.

## 3. Custom Hooks (`frontend/src/hooks/`)
- **Problem solved:** Keeping `fetch` / `axios` logic out of `App.tsx` so UI components stay clean and testable.
- **Example (`useChat.ts`):** Encapsulates `conversations`, `messages`, `chatLoading`, `chatError`, and `handleSendMessage`, using `useCallback` so child components don't re-render unnecessarily.
- **Try it yourself:** Open `frontend/src/hooks/useHealth.ts` and trace how `useEffect` triggers `refreshHealth()` once on mount.

## 4. API Response Typing (`frontend/src/services/apiClient.ts`)
- **Generics:** `apiClient.post<ChatResponse>("/api/chat", params)` tells TypeScript that `data` has type `ChatResponse`.
- **Type Narrowing:** `extractApiError(error: unknown)` uses `if (error instanceof AxiosError)` and `if (error instanceof Error)` to safely extract a human-readable message from an `unknown` catch value without using `any`.

