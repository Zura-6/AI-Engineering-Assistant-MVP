import { FormEvent, KeyboardEvent, useState } from "react";
import { Send, Trash2 } from "lucide-react";

interface ChatInputProps {
  onSend: (message: string) => void;
  onClearConversation?: () => void;
  disabled?: boolean;
  useRag: boolean;
  onToggleRag: (next: boolean) => void;
  strictRag: boolean;
  onToggleStrictRag: (next: boolean) => void;
  hasMessages: boolean;
}

export function ChatInput({
  onSend,
  onClearConversation,
  disabled = false,
  useRag,
  onToggleRag,
  strictRag,
  onToggleStrictRag,
  hasMessages,
}: ChatInputProps) {
  const [text, setText] = useState("");

  const handleSubmit = (e?: FormEvent) => {
    e?.preventDefault();
    const trimmed = text.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setText("");
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <form className="chat-input-wrapper" onSubmit={handleSubmit}>
      <div className="chat-controls-bar">
        <label className="toggle-control">
          <input
            type="checkbox"
            checked={useRag}
            onChange={(e) => onToggleRag(e.target.checked)}
          />
          <span>Use Knowledge Base (RAG)</span>
        </label>
        {useRag && (
          <label className="toggle-control">
            <input
              type="checkbox"
              checked={strictRag}
              onChange={(e) => onToggleStrictRag(e.target.checked)}
            />
            <span>Strict Document Mode</span>
          </label>
        )}
        {hasMessages && onClearConversation && (
          <button
            type="button"
            className="btn-ghost-sm"
            onClick={onClearConversation}
            disabled={disabled}
            title="Clear current conversation"
          >
            <Trash2 size={14} />
            <span>Clear Chat</span>
          </button>
        )}
      </div>
      <div className="chat-input-box">
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask an engineering question or query your uploaded documents..."
          rows={2}
          disabled={disabled}
          aria-label="Chat message input"
        />
        <button
          type="submit"
          className="btn-primary send-btn"
          disabled={disabled || !text.trim()}
          aria-label="Send message"
        >
          <Send size={16} />
          <span>Send</span>
        </button>
      </div>
    </form>
  );
}

