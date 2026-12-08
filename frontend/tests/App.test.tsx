import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import App from "../src/App";
import * as apiClient from "../src/services/apiClient";

vi.mock("../src/services/apiClient", async (importOriginal) => {
  const actual = await importOriginal<typeof apiClient>();
  return {
    ...actual,
    fetchHealth: vi.fn(),
    fetchAIHealth: vi.fn(),
    listConversations: vi.fn(),
    listDocuments: vi.fn(),
    createConversation: vi.fn(),
    sendChatMessage: vi.fn(),
    uploadDocument: vi.fn(),
  };
});

describe("AI Engineering Assistant Frontend", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(apiClient.fetchHealth).mockResolvedValue({
      status: "ok",
      app_name: "AI Engineering Assistant",
      environment: "development",
    });
    vi.mocked(apiClient.fetchAIHealth).mockResolvedValue({
      status: "ok",
      ollama_reachable: true,
      ollama_base_url: "http://localhost:11434",
      chat_model: "llama3.2",
      chat_model_available: true,
      embed_model: "nomic-embed-text",
      embed_model_available: true,
      available_models: ["llama3.2:latest", "nomic-embed-text:latest"],
      message: "Ollama is reachable",
    });
    vi.mocked(apiClient.listConversations).mockResolvedValue([]);
    vi.mocked(apiClient.listDocuments).mockResolvedValue({
      documents: [],
      total: 0,
    });
  });

  it("renders welcome screen, sends a message, and displays source citations", async () => {
    const user = userEvent.setup();

    vi.mocked(apiClient.createConversation).mockResolvedValue({
      id: "conv-1",
      title: "How does RAG work?",
      created_at: "2026-11-30T10:00:00Z",
      updated_at: "2026-11-30T10:00:00Z",
    });

    vi.mocked(apiClient.sendChatMessage).mockResolvedValue({
      conversation_id: "conv-1",
      conversation_title: "How does RAG work?",
      user_message: {
        id: "msg-1",
        conversation_id: "conv-1",
        role: "user",
        content: "How does RAG work?",
        sources: [],
        answer_mode: null,
        created_at: "2026-11-30T10:00:01Z",
      },
      assistant_message: {
        id: "msg-2",
        conversation_id: "conv-1",
        role: "assistant",
        content: "RAG retrieves relevant chunks from ChromaDB [Source 1].",
        sources: [
          {
            citation_id: "Source 1",
            document_id: "doc-1",
            filename: "rag_guide.md",
            chunk_index: 0,
            page_number: null,
            score: 0.91,
            excerpt: "ChromaDB stores vector embeddings for retrieval.",
          },
        ],
        answer_mode: "rag",
        created_at: "2026-11-30T10:00:02Z",
      },
    });

    render(<App />);

    const input = screen.getByLabelText("Chat message input");
    await user.type(input, "How does RAG work?");
    await user.click(screen.getByRole("button", { name: /send message/i }));

    await waitFor(() => {
      expect(
        screen.getByText(/RAG retrieves relevant chunks from ChromaDB/i)
      ).toBeInTheDocument();
    });

    expect(screen.getByText("Grounded in Docs")).toBeInTheDocument();
    expect(screen.getByText("Sources (1)")).toBeInTheDocument();

    // Expand citation to inspect excerpt
    await user.click(screen.getByText(/rag_guide\.md/i));
    expect(
      screen.getByText("ChromaDB stores vector embeddings for retrieval.")
    ).toBeInTheDocument();
  });

  it("displays loading and error states when chat fails", async () => {
    const user = userEvent.setup();
    vi.mocked(apiClient.createConversation).mockResolvedValue({
      id: "conv-err",
      title: "Test error",
      created_at: "2026-11-30T10:00:00Z",
      updated_at: "2026-11-30T10:00:00Z",
    });
    vi.mocked(apiClient.sendChatMessage).mockRejectedValue(
      new Error("Ollama service unavailable")
    );

    render(<App />);
    const input = screen.getByLabelText("Chat message input");
    await user.type(input, "Test error");
    await user.click(screen.getByRole("button", { name: /send message/i }));

    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent("Ollama service unavailable");
    });
  });

  it("navigates to Knowledge Base and uploads a document", async () => {
    const user = userEvent.setup();
    vi.mocked(apiClient.uploadDocument).mockResolvedValue({
      document: {
        id: "doc-99",
        filename: "spec.md",
        file_type: "md",
        file_size_bytes: 512,
        version: 1,
        chunk_count: 2,
        status: "indexed",
        error_message: null,
        created_at: "2026-11-30T10:00:00Z",
      },
      message: "Document 'spec.md' indexed into 2 chunks.",
    });

    render(<App />);
    await user.click(screen.getByRole("button", { name: /knowledge base/i }));

    const fileInput = screen.getByLabelText("Upload document file");
    const file = new File(["# Spec\nDetails"], "spec.md", { type: "text/markdown" });
    await user.upload(fileInput, file);

    await waitFor(() => {
      expect(
        screen.getByText("Document 'spec.md' indexed into 2 chunks.")
      ).toBeInTheDocument();
    });
  });
});

