import { useCallback, useEffect, useState } from "react";
import { Sidebar, type ActiveTab } from "./components/Sidebar";
import { ChatPage } from "./pages/ChatPage";
import { KnowledgeBasePage } from "./pages/KnowledgeBasePage";
import { ResearchPage } from "./pages/ResearchPage";
import { SettingsPage } from "./pages/SettingsPage";
import {
  createConversation,
  deleteConversation,
  deleteDocument,
  extractApiError,
  fetchAIHealth,
  fetchHealth,
  getConversation,
  listConversations,
  listDocuments,
  runResearchWorkflow,
  semanticSearch,
  sendChatMessage,
  uploadDocument,
} from "./services/apiClient";
import type {
  AIHealthStatus,
  ChatMessage,
  ConversationSummary,
  DocumentItem,
  HealthStatus,
  SourceCitation,
} from "./types/api";

export function App() {
  const [activeTab, setActiveTab] = useState<ActiveTab>("chat");
  const [backendHealth, setBackendHealth] = useState<HealthStatus | null>(null);
  const [aiHealth, setAiHealth] = useState<AIHealthStatus | null>(null);

  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [conversationTitle, setConversationTitle] = useState("New Conversation");
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  const [chatLoading, setChatLoading] = useState(false);
  const [chatError, setChatError] = useState<string | null>(null);
  const [useRag, setUseRag] = useState(true);
  const [strictRag, setStrictRag] = useState(false);
  const [topK, setTopK] = useState(5);

  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [docError, setDocError] = useState<string | null>(null);
  const [docStatusMessage, setDocStatusMessage] = useState<string | null>(null);

  const refreshHealth = useCallback(async () => {
    try {
      const [h, ai] = await Promise.all([fetchHealth(), fetchAIHealth()]);
      setBackendHealth(h);
      setAiHealth(ai);
    } catch {
      setBackendHealth(null);
      setAiHealth(null);
    }
  }, []);

  const refreshConversations = useCallback(async () => {
    try {
      const list = await listConversations();
      setConversations(list);
    } catch {
      // Handled gracefully when backend is starting
    }
  }, []);

  const refreshDocuments = useCallback(async () => {
    try {
      const res = await listDocuments();
      setDocuments(res.documents);
    } catch {
      // Handled gracefully when backend is starting
    }
  }, []);

  useEffect(() => {
    refreshHealth();
    refreshConversations();
    refreshDocuments();
  }, [refreshHealth, refreshConversations, refreshDocuments]);

  const handleSelectConversation = async (id: string) => {
    setChatError(null);
    try {
      const detail = await getConversation(id);
      setActiveConversationId(detail.id);
      setConversationTitle(detail.title);
      setMessages(detail.messages);
    } catch (err) {
      setChatError(extractApiError(err, "Failed to load conversation."));
    }
  };

  const handleNewChat = () => {
    setActiveConversationId(null);
    setConversationTitle("New Conversation");
    setMessages([]);
    setChatError(null);
    setActiveTab("chat");
  };

  const handleDeleteConversation = async (id: string) => {
    try {
      await deleteConversation(id);
      setConversations((prev) => prev.filter((c) => c.id !== id));
      if (activeConversationId === id) {
        handleNewChat();
      }
    } catch (err) {
      setChatError(extractApiError(err, "Failed to delete conversation."));
    }
  };

  const handleClearConversation = async () => {
    if (activeConversationId) {
      await handleDeleteConversation(activeConversationId);
    } else {
      setMessages([]);
    }
  };

  const handleSendMessage = async (text: string) => {
    setChatLoading(true);
    setChatError(null);
    try {
      let targetConversationId = activeConversationId;
      if (!targetConversationId) {
        const created = await createConversation(text.slice(0, 60));
        targetConversationId = created.id;
        setActiveConversationId(created.id);
        setConversationTitle(created.title);
      }

      const response = await sendChatMessage({
        message: text,
        conversation_id: targetConversationId,
        use_rag: useRag,
        strict_rag: strictRag,
        top_k: topK,
      });

      setActiveConversationId(response.conversation_id);
      setConversationTitle(response.conversation_title);
      setMessages((prev) => [
        ...prev,
        response.user_message,
        response.assistant_message,
      ]);
      await refreshConversations();
    } catch (err) {
      setChatError(extractApiError(err, "Failed to send message."));
    } finally {
      setChatLoading(false);
    }
  };

  const handleUploadDocument = async (file: File) => {
    setIsUploading(true);
    setDocError(null);
    setDocStatusMessage(null);
    try {
      const res = await uploadDocument(file);
      setDocStatusMessage(res.message);
      await refreshDocuments();
    } catch (err) {
      setDocError(extractApiError(err, "Document upload failed."));
      await refreshDocuments();
    } finally {
      setIsUploading(false);
    }
  };

  const handleDeleteDocument = async (documentId: string) => {
    setDocError(null);
    setDocStatusMessage(null);
    try {
      await deleteDocument(documentId);
      setDocuments((prev) => prev.filter((d) => d.id !== documentId));
      setDocStatusMessage("Document removed from SQLite and ChromaDB.");
    } catch (err) {
      setDocError(extractApiError(err, "Failed to delete document."));
    }
  };

  const handleSemanticSearch = async (query: string): Promise<SourceCitation[]> => {
    setDocError(null);
    try {
      const res = await semanticSearch({ query, top_k: topK });
      return res.results;
    } catch (err) {
      setDocError(extractApiError(err, "Semantic search failed."));
      return [];
    }
  };

  const handleRunResearch = async (params: {
    question: string;
    top_k: number;
    min_score: number;
  }) => {
    try {
      return await runResearchWorkflow(params);
    } catch (err) {
      throw new Error(extractApiError(err, "Research workflow failed."));
    }
  };

  return (
    <div className="app-shell">
      <Sidebar
        activeTab={activeTab}
        onSelectTab={setActiveTab}
        conversations={conversations}
        activeConversationId={activeConversationId}
        onSelectConversation={handleSelectConversation}
        onNewChat={handleNewChat}
        onDeleteConversation={handleDeleteConversation}
        aiHealth={aiHealth}
      />

      <main className="main-area">
        {activeTab === "chat" && (
          <ChatPage
            messages={messages}
            conversationTitle={conversationTitle}
            isLoading={chatLoading}
            error={chatError}
            useRag={useRag}
            strictRag={strictRag}
            onToggleRag={setUseRag}
            onToggleStrictRag={setStrictRag}
            onSend={handleSendMessage}
            onClearConversation={handleClearConversation}
            onDismissError={() => setChatError(null)}
          />
        )}

        {activeTab === "knowledge" && (
          <KnowledgeBasePage
            documents={documents}
            isUploading={isUploading}
            error={docError}
            statusMessage={docStatusMessage}
            onUpload={handleUploadDocument}
            onDelete={handleDeleteDocument}
            onSearch={handleSemanticSearch}
          />
        )}

        {activeTab === "research" && (
          <ResearchPage onRunResearch={handleRunResearch} />
        )}

        {activeTab === "settings" && (
          <SettingsPage
            backendHealth={backendHealth}
            aiHealth={aiHealth}
            topK={topK}
            onChangeTopK={setTopK}
            onRefreshHealth={refreshHealth}
          />
        )}
      </main>
    </div>
  );
}

export default App;
