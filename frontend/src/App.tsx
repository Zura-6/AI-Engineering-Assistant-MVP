import { useCallback, useState } from "react";
import { Sidebar, type ActiveTab } from "./components/Sidebar";
import { useChat } from "./hooks/useChat";
import { useDocuments } from "./hooks/useDocuments";
import { useHealth } from "./hooks/useHealth";
import { ChatPage } from "./pages/ChatPage";
import { KnowledgeBasePage } from "./pages/KnowledgeBasePage";
import { ResearchPage } from "./pages/ResearchPage";
import { SettingsPage } from "./pages/SettingsPage";
import { extractApiError, runResearchWorkflow } from "./services/apiClient";

export function App() {
  const [activeTab, setActiveTab] = useState<ActiveTab>("chat");
  const [topK, setTopK] = useState(5);

  const { backendHealth, aiHealth, refreshHealth } = useHealth();
  const {
    documents,
    isUploading,
    docError,
    docStatusMessage,
    handleUploadDocument,
    handleDeleteDocument,
    handleSemanticSearch,
  } = useDocuments(topK);
  const chat = useChat(topK);

  const handleRunResearch = useCallback(
    async (params: { question: string; top_k: number; min_score: number }) => {
      try {
        return await runResearchWorkflow(params);
      } catch (err) {
        throw new Error(extractApiError(err, "Research workflow failed."));
      }
    },
    []
  );

  return (
    <div className="app-shell">
      <Sidebar
        activeTab={activeTab}
        onSelectTab={setActiveTab}
        conversations={chat.conversations}
        activeConversationId={chat.activeConversationId}
        onSelectConversation={chat.handleSelectConversation}
        onNewChat={() => {
          chat.handleNewChat();
          setActiveTab("chat");
        }}
        onDeleteConversation={chat.handleDeleteConversation}
        aiHealth={aiHealth}
      />

      <main className="main-area">
        {activeTab === "chat" && (
          <ChatPage
            messages={chat.messages}
            conversationTitle={chat.conversationTitle}
            isLoading={chat.chatLoading}
            error={chat.chatError}
            useRag={chat.useRag}
            strictRag={chat.strictRag}
            onToggleRag={chat.setUseRag}
            onToggleStrictRag={chat.setStrictRag}
            onSend={chat.handleSendMessage}
            onClearConversation={chat.handleClearConversation}
            onDismissError={chat.dismissChatError}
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
