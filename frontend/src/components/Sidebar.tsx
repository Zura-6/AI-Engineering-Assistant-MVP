import {
  BookOpen,
  Cpu,
  FlaskConical,
  MessageSquare,
  Plus,
  Settings,
  Trash2,
} from "lucide-react";
import type { AIHealthStatus, ConversationSummary } from "../types/api";

export type ActiveTab = "chat" | "knowledge" | "research" | "settings";

interface SidebarProps {
  activeTab: ActiveTab;
  onSelectTab: (tab: ActiveTab) => void;
  conversations: ConversationSummary[];
  activeConversationId: string | null;
  onSelectConversation: (id: string) => void;
  onNewChat: () => void;
  onDeleteConversation: (id: string) => void;
  aiHealth: AIHealthStatus | null;
}

export function Sidebar({
  activeTab,
  onSelectTab,
  conversations,
  activeConversationId,
  onSelectConversation,
  onNewChat,
  onDeleteConversation,
  aiHealth,
}: SidebarProps) {
  const aiReady = aiHealth?.status === "ok";

  return (
    <aside className="sidebar" aria-label="Primary navigation">
      <div className="sidebar-brand">
        <Cpu size={20} className="brand-icon" />
        <div>
          <div className="brand-title">AI Eng Assistant</div>
          <div className="brand-subtitle">Local RAG Workspace</div>
        </div>
      </div>

      <button type="button" className="btn-primary new-chat-btn" onClick={onNewChat}>
        <Plus size={16} />
        <span>New Chat</span>
      </button>

      <nav className="sidebar-nav">
        <button
          type="button"
          className={`nav-item ${activeTab === "chat" ? "active" : ""}`}
          onClick={() => onSelectTab("chat")}
        >
          <MessageSquare size={16} />
          <span>Chat</span>
        </button>
        <button
          type="button"
          className={`nav-item ${activeTab === "knowledge" ? "active" : ""}`}
          onClick={() => onSelectTab("knowledge")}
        >
          <BookOpen size={16} />
          <span>Knowledge Base</span>
        </button>
        <button
          type="button"
          className={`nav-item ${activeTab === "research" ? "active" : ""}`}
          onClick={() => onSelectTab("research")}
        >
          <FlaskConical size={16} />
          <span>Research Workflow</span>
        </button>
        <button
          type="button"
          className={`nav-item ${activeTab === "settings" ? "active" : ""}`}
          onClick={() => onSelectTab("settings")}
        >
          <Settings size={16} />
          <span>Settings &amp; Status</span>
        </button>
      </nav>

      <div className="sidebar-section-label">Conversations</div>
      <div className="conversation-list">
        {conversations.length === 0 ? (
          <p className="empty-hint">No saved conversations yet.</p>
        ) : (
          conversations.map((convo) => (
            <div
              key={convo.id}
              className={`conversation-item ${
                activeTab === "chat" && convo.id === activeConversationId ? "active" : ""
              }`}
            >
              <button
                type="button"
                className="conversation-select"
                onClick={() => {
                  onSelectConversation(convo.id);
                  onSelectTab("chat");
                }}
                title={convo.title}
              >
                {convo.title}
              </button>
              <button
                type="button"
                className="icon-delete-btn"
                onClick={() => onDeleteConversation(convo.id)}
                aria-label={`Delete conversation ${convo.title}`}
                title="Delete conversation"
              >
                <Trash2 size={13} />
              </button>
            </div>
          ))
        )}
      </div>

      <div className="sidebar-footer">
        <span className={`status-dot ${aiReady ? "online" : "offline"}`} />
        <span className="status-text">
          {aiHealth
            ? aiReady
              ? `Ollama Ready (${aiHealth.chat_model})`
              : "Ollama Degraded / Offline"
            : "Checking AI status..."}
        </span>
      </div>
    </aside>
  );
}

