import { AlertCircle, Loader2, Sparkles } from "lucide-react";
import type { ChatMessage } from "../types/api";
import { ChatInput } from "../components/ChatInput";
import { MessageBubble } from "../components/MessageBubble";

interface ChatPageProps {
  messages: ChatMessage[];
  conversationTitle: string;
  isLoading: boolean;
  error: string | null;
  useRag: boolean;
  strictRag: boolean;
  onToggleRag: (next: boolean) => void;
  onToggleStrictRag: (next: boolean) => void;
  onSend: (message: string) => void;
  onClearConversation: () => void;
  onDismissError: () => void;
}

const STARTER_PROMPTS = [
  "Summarize the key architecture decisions in our uploaded documents.",
  "What error handling and retry policies are documented?",
  "Explain how semantic search and RAG work in this system.",
];

export function ChatPage({
  messages,
  conversationTitle,
  isLoading,
  error,
  useRag,
  strictRag,
  onToggleRag,
  onToggleStrictRag,
  onSend,
  onClearConversation,
  onDismissError,
}: ChatPageProps) {
  return (
    <div className="page-container chat-page">
      <header className="page-header">
        <div>
          <h1>{conversationTitle || "New Conversation"}</h1>
          <p className="page-subtitle">
            {useRag
              ? strictRag
                ? "Strict Document Mode: answers only from uploaded knowledge base"
                : "RAG Mode: retrieves relevant document chunks with citations"
              : "Direct LLM Mode: general engineering chat without document retrieval"}
          </p>
        </div>
      </header>

      <div className="messages-scroll">
        {messages.length === 0 ? (
          <div className="welcome-panel">
            <Sparkles size={28} className="welcome-icon" />
            <h2>AI Engineering Assistant</h2>
            <p>
              Ask questions about your uploaded technical specs, runbooks, and PDFs, or chat
              directly with your local Llama 3.2 model.
            </p>
            <div className="starter-grid">
              {STARTER_PROMPTS.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  className="starter-card"
                  onClick={() => onSend(prompt)}
                  disabled={isLoading}
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="messages-list">
            {messages.map((msg) => (
              <MessageBubble key={msg.id} message={msg} />
            ))}
          </div>
        )}

        {isLoading && (
          <div className="loading-indicator" role="status" aria-live="polite">
            <Loader2 size={16} className="spin" />
            <span>Generating response...</span>
          </div>
        )}
      </div>

      {error && (
        <div className="error-banner" role="alert">
          <AlertCircle size={16} />
          <span>{error}</span>
          <button type="button" className="btn-ghost-sm" onClick={onDismissError}>
            Dismiss
          </button>
        </div>
      )}

      <ChatInput
        onSend={onSend}
        onClearConversation={onClearConversation}
        disabled={isLoading}
        useRag={useRag}
        onToggleRag={onToggleRag}
        strictRag={strictRag}
        onToggleStrictRag={onToggleStrictRag}
        hasMessages={messages.length > 0}
      />
    </div>
  );
}

