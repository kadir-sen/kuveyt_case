import {
  DashboardSummary,
  FeedbackResponse,
  RecommendationRun,
  RecommendationRunResponse,
  RequestDetailResponse,
  RequestPayload,
  Solution,
} from "../types";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
    },
    ...init,
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: "İstek başarısız oldu" }));
    throw new Error(body.detail || "İstek başarısız oldu");
  }

  return response.json() as Promise<T>;
}

export const api = {
  getDashboard: () => request<DashboardSummary>("/dashboard/summary"),
  getSolutions: (search = "") => request<Solution[]>(`/solutions${search ? `?search=${encodeURIComponent(search)}` : ""}`),
  getSolution: (id: number) => request<Solution>(`/solutions/${id}`),
  reindexSolutions: () =>
    request<{ collection: string; indexed_solution_count: number; retrieval_source: string }>("/solutions/reindex", {
      method: "POST",
    }),
  getExamples: () => request<RequestPayload[]>("/requests/examples"),
  createRequest: (payload: RequestPayload) =>
    request<{ id: number }>("/requests", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  runRecommendation: (payload: { request_id: number; run_type: string; top_k: number; missing_capability_text?: string }) =>
    request<RecommendationRunResponse>("/recommendations/run", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getRecommendationRun: (id: number) => request<RecommendationRun>(`/recommendations/${id}`),
  getRequestDetail: (id: number) => request<RequestDetailResponse>(`/requests/${id}`),
  acceptFeedback: (payload: { request_id: number; recommendation_run_id: number; recommendation_candidate_id: number; feedback_notes: string }) =>
    request<FeedbackResponse>("/feedback/accept", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  rejectFeedback: (payload: {
    request_id: number;
    recommendation_run_id: number;
    recommendation_candidate_id: number;
    missing_capability_text: string;
    feedback_notes: string;
  }) =>
    request<FeedbackResponse>("/feedback/reject", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getGapAnalysis: (requestId: number) => request(`/gap-analysis/${requestId}`),
};
