import axios, { AxiosError } from "axios";
import type {
  AgentResearchResponse,
  AIHealthStatus,
  ChatResponse,
  ConversationDetail,
  ConversationSummary,
  DocumentListResponse,
  DocumentUploadResponse,
  HealthStatus,
  ResearchResponse,
  RetrievalMode,
  SearchResponse,
} from "../types/api";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
});

export function extractApiError(error: unknown, fallback = "Request failed."): string {
  if (error instanceof AxiosError) {
    const detail = (error.response?.data as { detail?: string } | undefined)?.detail;
    if (detail) return detail;
    if (error.message) return error.message;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return fallback;
}

export async function fetchHealth(): Promise<HealthStatus> {
  const { data } = await apiClient.get<HealthStatus>("/health");
  return data;
}

export async function fetchAIHealth(): Promise<AIHealthStatus> {
  const { data } = await apiClient.get<AIHealthStatus>("/health/ai");
  return data;
}

export async function listConversations(): Promise<ConversationSummary[]> {
  const { data } = await apiClient.get<ConversationSummary[]>("/api/conversations");
  return data;
}

export async function createConversation(title = "New Conversation"): Promise<ConversationSummary> {
  const { data } = await apiClient.post<ConversationSummary>("/api/conversations", { title });
  return data;
}

export async function getConversation(conversationId: string): Promise<ConversationDetail> {
  const { data } = await apiClient.get<ConversationDetail>(
    `/api/conversations/${conversationId}`
  );
  return data;
}

export async function deleteConversation(conversationId: string): Promise<void> {
  await apiClient.delete(`/api/conversations/${conversationId}`);
}

export async function sendChatMessage(params: {
  message: string;
  conversation_id?: string | null;
  use_rag: boolean;
  strict_rag: boolean;
  top_k: number;
}): Promise<ChatResponse> {
  const { data } = await apiClient.post<ChatResponse>("/api/chat", params);
  return data;
}

export async function listDocuments(): Promise<DocumentListResponse> {
  const { data } = await apiClient.get<DocumentListResponse>("/api/documents");
  return data;
}

export async function uploadDocument(file: File): Promise<DocumentUploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await apiClient.post<DocumentUploadResponse>(
    "/api/documents/upload",
    formData,
    { headers: { "Content-Type": "multipart/form-data" } }
  );
  return data;
}

export async function deleteDocument(documentId: string): Promise<void> {
  await apiClient.delete(`/api/documents/${documentId}`);
}

export async function reindexDocument(documentId: string): Promise<DocumentUploadResponse> {
  const { data } = await apiClient.post<DocumentUploadResponse>(
    `/api/documents/${documentId}/reindex`
  );
  return data;
}

export async function semanticSearch(params: {
  query: string;
  top_k?: number;
  min_score?: number;
  retrieval_mode?: RetrievalMode;
}): Promise<SearchResponse> {
  const { data } = await apiClient.post<SearchResponse>("/api/search", params);
  return data;
}

export async function runResearchWorkflow(params: {
  question: string;
  top_k?: number;
  min_score?: number;
}): Promise<ResearchResponse> {
  const { data } = await apiClient.post<ResearchResponse>("/api/research", params);
  return data;
}

export async function runAgentResearch(params: {
  question: string;
  max_iterations?: number;
}): Promise<AgentResearchResponse> {
  const { data } = await apiClient.post<AgentResearchResponse>(
    "/api/agent/research",
    params
  );
  return data;
}

