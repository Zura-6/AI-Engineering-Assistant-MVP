import { useCallback, useEffect, useState } from "react";
import {
  createConversation,
  deleteConversation,
  extractApiError,
  getConversation,
  listConversations,
  sendChatMessage,
} from "../services/apiClient";
import type { ChatMessage, ConversationSummary } from "../types/api";

export function useChat(topK: number) {
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [conversationTitle, setConversationTitle] = useState("New Conversation");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [chatLoading, setChatLoading] = useState(false);
  const [chatError, setChatError] = useState<string | null>(null);
  const [useRag, setUseRag] = useState(true);
  const [strictRag, setStrictRag] = useState(false);

  const refreshConversations = useCallback(async () => {
    try {
      const list = await listConversations();
      setConversations(list);
    } catch {
      // Handled gracefully during initial startup
    }
  }, []);

  useEffect(() => {
    void refreshConversations();
  }, [refreshConversations]);

  const handleSelectConversation = useCallback(async (id: string) => {
    setChatError(null);
    try {
      const detail = await getConversation(id);
      setActiveConversationId(detail.id);
      setConversationTitle(detail.title);
      setMessages(detail.messages);
    } catch (err) {
      setChatError(extractApiError(err, "Failed to load conversation."));
    }
  }, []);

  const handleNewChat = useCallback(() => {
    setActiveConversationId(null);
    setConversationTitle("New Conversation");
    setMessages([]);
    setChatError(null);
  }, []);

  const handleDeleteConversation = useCallback(
    async (id: string) => {
      try {
        await deleteConversation(id);
        setConversations((prev) => prev.filter((c) => c.id !== id));
        if (activeConversationId === id) {
          handleNewChat();
        }
      } catch (err) {
        setChatError(extractApiError(err, "Failed to delete conversation."));
      }
    },
    [activeConversationId, handleNewChat]
  );

  const handleClearConversation = useCallback(async () => {
    if (activeConversationId) {
      await handleDeleteConversation(activeConversationId);
    } else {
      setMessages([]);
    }
  }, [activeConversationId, handleDeleteConversation]);

  const handleSendMessage = useCallback(
    async (text: string) => {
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
    },
    [activeConversationId, useRag, strictRag, topK, refreshConversations]
  );

  return {
    conversations,
    activeConversationId,
    conversationTitle,
    messages,
    chatLoading,
    chatError,
    useRag,
    strictRag,
    setUseRag,
    setStrictRag,
    dismissChatError: () => setChatError(null),
    handleSelectConversation,
    handleNewChat,
    handleDeleteConversation,
    handleClearConversation,
    handleSendMessage,
  };
}

