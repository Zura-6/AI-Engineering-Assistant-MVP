export type AnswerMode = "rag" | "general" | "insufficient_evidence";

export interface HealthStatus {
  status: string;
  app_name: string;
  environment: string;
}

export interface AIHealthStatus {
  status: string;
  ollama_reachable: boolean;
  ollama_base_url: string;
  chat_model: string;
  chat_model_available: boolean;
  embed_model: string;
  embed_model_available: boolean;
  available_models: string[];
  message: string;
}

export interface SourceCitation {
  citation_id: string;
  document_id: string;
  filename: string;
  chunk_index: number;
  page_number: number | null;
  score: number;
  excerpt: string;
}

export interface ChatMessage {
  id: string;
  conversation_id: string;
  role: "user" | "assistant" | string;
  content: string;
  sources: SourceCitation[];
  answer_mode: AnswerMode | null;
  created_at: string;
}

export interface ConversationSummary {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ConversationDetail extends ConversationSummary {
  messages: ChatMessage[];
}

export interface ChatResponse {
  conversation_id: string;
  conversation_title: string;
  user_message: ChatMessage;
  assistant_message: ChatMessage;
}

export type RetrievalMode = "hybrid" | "semantic" | "keyword";

export interface DocumentItem {
  id: string;
  filename: string;
  file_type: string;
  file_size_bytes: number;
  version: number;
  chunk_count: number;
  status: string;
  error_message: string | null;
  created_at: string;
}

export interface DocumentListResponse {
  documents: DocumentItem[];
  total: number;
}

export interface DocumentUploadResponse {
  document: DocumentItem;
  message: string;
}

export interface SearchResponse {
  query: string;
  results: SourceCitation[];
  total_results: number;
  message: string;
}

export interface ResearchStep {
  step_number: number;
  name: string;
  status: string;
  detail: string;
}

export interface ResearchResponse {
  question: string;
  status: string;
  steps: ResearchStep[];
  summary: string;
  key_findings: string[];
  gaps_and_limitations: string[];
  sources: SourceCitation[];
}

export interface ToolCallLog {
  iteration: number;
  tool_name: string;
  arguments: Record<string, unknown>;
  rationale: string;
  status: "completed" | "failed" | "rejected";
  duration_ms: number;
  result_summary: string;
  error: string | null;
}

export interface AgentResearchReport {
  research_question: string;
  methodology: string;
  findings: string[];
  supporting_evidence: string[];
  source_references: SourceCitation[];
  unanswered_questions: string[];
  limitations: string[];
  conclusion: string;
}

export interface AgentResearchResponse {
  run_id: string;
  status: "completed" | "insufficient_evidence" | "cancelled" | "timed_out" | "failed";
  iterations_executed: number;
  plan: string[];
  tool_calls: ToolCallLog[];
  report: AgentResearchReport;
}

