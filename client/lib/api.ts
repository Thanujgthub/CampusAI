const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface UserProfile {
  id: string;
  name: string;
  email: string;
  role: "student" | "admin";
  is_active: boolean;
  created_at?: string;
  last_login_at?: string;
}

export interface SourceItem {
  source_id: string;
  document_id: string;
  document_title: string;
  page?: number | null;
  section?: string | null;
  excerpt: string;
  relevance_score?: number | null;
}

export interface ChatMessage {
  id: string;
  conversation_id: string;
  role: "user" | "assistant" | "system";
  content: string;
  model?: string;
  status?: string;
  sources?: SourceItem[];
  created_at?: string;
}

export interface Conversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  messages?: ChatMessage[];
}

export interface DocumentItem {
  id: string;
  title: string;
  original_filename: string;
  mime_type: string;
  file_size: number;
  category?: string;
  department?: string;
  academic_year?: string;
  status: "UPLOADED" | "PROCESSING" | "READY" | "FAILED" | "ARCHIVED" | "DELETING";
  chunk_count: number;
  uploaded_by?: string;
  error_message?: string;
  created_at: string;
  updated_at: string;
}

export interface DocumentDetail extends DocumentItem {
  chunks: {
    id: string;
    chunk_index: number;
    text: string;
    page_number?: number;
    section_title?: string;
    token_count?: number;
    created_at?: string;
  }[];
}

export interface AnalyticsOverview {
  total_documents: number;
  active_documents: number;
  processing_documents: number;
  failed_documents: number;
  total_chunks: number;
  total_conversations: number;
  total_questions: number;
  unknown_rate_percentage: number;
  avg_latency_ms: number;
}

export interface FeedbackSummaryItem {
  id: string;
  message_id: string;
  question?: string;
  rating: string;
  comment?: string;
  sources_used: string[];
  created_at?: string;
}

export interface FeedbackAnalyticsResponse {
  positive_count: number;
  negative_count: number;
  satisfaction_rate: number;
  recent_feedback: FeedbackSummaryItem[];
}

export interface RetrievalDiagnostic {
  id: string;
  query: string;
  top_k: number;
  selected_count: number;
  average_score: number;
  latency_ms: number;
  created_at?: string;
}

export interface RetrievalAnalyticsResponse {
  diagnostics: RetrievalDiagnostic[];
}

export function getAuthToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("campusai_token");
}

export function setAuthToken(token: string) {
  if (typeof window !== "undefined") {
    localStorage.setItem("campusai_token", token);
  }
}

export function removeAuthToken() {
  if (typeof window !== "undefined") {
    localStorage.removeItem("campusai_token");
    localStorage.removeItem("campusai_user");
  }
}

export async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getAuthToken();
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  };

  if (token && !headers["Authorization"]) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  if (!headers["Content-Type"] && !(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let errorData = { error: { message: "An unexpected error occurred", code: "UNKNOWN" } };
    try {
      errorData = await response.json();
    } catch {
      // ignore json parse error
    }
    throw new Error(errorData.error?.message || `Request failed with status ${response.status}`);
  }

  return response.json();
}
