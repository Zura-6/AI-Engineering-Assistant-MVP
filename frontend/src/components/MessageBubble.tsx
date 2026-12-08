import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Bot, Check, Copy, User } from "lucide-react";
import type { AnswerMode, ChatMessage } from "../types/api";
import { SourceCitations } from "./SourceCitations";

interface MessageBubbleProps {
  message: ChatMessage;
}

const MODE_LABELS: Record<AnswerMode, { label: string; className: string }> = {
  rag: { label: "Grounded in Docs", className: "badge-rag" },
  general: { label: "General Knowledge", className: "badge-general" },
  insufficient_evidence: {
    label: "Insufficient Evidence",
    className: "badge-warn",
  },
};

export function MessageBubble({ message }: MessageBubbleProps) {
  const [copied, setCopied] = useState(false);
  const isUser = message.role === "user";
  const modeMeta = message.answer_mode ? MODE_LABELS[message.answer_mode] : null;

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(message.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      // Clipboard unavailable in some environments
    }
  };

  return (
    <article
      className={`message-row ${isUser ? "message-user" : "message-assistant"}`}
      aria-label={isUser ? "User message" : "Assistant message"}
    >
      <div className="message-avatar" aria-hidden="true">
        {isUser ? <User size={16} /> : <Bot size={16} />}
      </div>
      <div className="message-body">
        <div className="message-header">
          <span className="message-role">{isUser ? "You" : "AI Assistant"}</span>
          {!isUser && modeMeta && (
            <span className={`mode-badge ${modeMeta.className}`}>{modeMeta.label}</span>
          )}
          {!isUser && (
            <button
              type="button"
              className="btn-ghost-sm"
              onClick={handleCopy}
              aria-label="Copy response"
              title="Copy response"
            >
              {copied ? <Check size={13} /> : <Copy size={13} />}
              <span>{copied ? "Copied" : "Copy"}</span>
            </button>
          )}
        </div>
        <div className="message-content">
          {isUser ? (
            <p>{message.content}</p>
          ) : (
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown>
          )}
        </div>
        {!isUser && <SourceCitations sources={message.sources} />}
      </div>
    </article>
  );
}

