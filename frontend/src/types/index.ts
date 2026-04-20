export type Solution = {
  id: number;
  solution_name: string;
  solution_type: string;
  business_problem_solved: string;
  usage_domain_or_department: string;
  owner_team: string;
  collaborating_teams: string[];
  input_data_sources: string[];
  output_type: string;
  infrastructure_requirements: Record<string, string | number | boolean | string[]>;
  deployment_type: string;
  regulation_or_data_sensitivity: string;
  success_metrics: string[];
  active_use_cases: string[];
  historical_requests_served: string[];
  technical_stack: string[];
  external_services_used: string[];
  databases_or_systems_connected: string[];
  created_for_request_summary: string;
  matching_profile_text: string;
  status: string;
  vector_sync_status: string;
  vector_last_indexed_at: string | null;
  created_at: string;
  updated_at: string;
};

export type RequestPayload = {
  request_title: string;
  request_description: string;
  department_or_domain: string;
  expected_output: string;
  input_data_sources: string[];
  deployment_preference: string;
  sensitivity_requirement: string;
  business_objective: string;
  known_similar_solution: string;
};

export type RequestRecord = RequestPayload & {
  id: number;
  request_profile_text: string;
  latest_decision_outcome: string | null;
  accepted_solution_id: number | null;
  status: string;
  created_at: string;
  updated_at: string;
};

export type RecommendationCandidate = {
  id: number;
  recommendation_run_id: number;
  solution_id: number;
  rank: number;
  semantic_similarity: number;
  output_compatibility: number;
  data_source_overlap: number;
  deployment_fit: number;
  sensitivity_fit: number;
  department_fit: number;
  final_score: number;
  decision_hint: string;
  explanation: string;
  score_breakdown: Record<string, number>;
  complementary_to_solution_id: number | null;
  created_at: string;
  solution: Solution;
};

export type RecommendationRun = {
  id: number;
  request_id: number;
  run_type: string;
  status: string;
  top_k_requested: number;
  semantic_query_text: string;
  missing_capability_text: string;
  missing_capability_profile_text: string;
  retrieval_source: string;
  recommended_action: string | null;
  created_at: string;
  candidates: RecommendationCandidate[];
};

export type FeedbackEvent = {
  id: number;
  request_id: number;
  recommendation_run_id: number | null;
  recommendation_candidate_id: number | null;
  feedback_type: string;
  missing_capability_text: string;
  feedback_notes: string;
  created_at: string;
};

export type GapAnalysis = {
  id: number;
  request_id: number;
  recommendation_run_id: number;
  primary_solution_id: number;
  missing_capability_text: string;
  missing_capability_profile_text: string;
  complementary_solution_ids: number[];
  recommended_action: string;
  rationale: string;
  collaboration_recommended: boolean;
  new_development_candidate: boolean;
  created_at: string;
};

export type RequestSolutionLink = {
  id: number;
  request_id: number;
  solution_id: number;
  relation_type: string;
  notes: string;
  created_at: string;
  solution: Solution;
};

export type DashboardSummary = {
  total_solutions: number;
  total_requests: number;
  accepted_matches: number;
  rejected_matches: number;
  new_development_candidates: number;
  vector_index_status: string;
  recent_requests: RequestRecord[];
};

export type RecommendationRunResponse = {
  request: RequestRecord;
  run: RecommendationRun;
};

export type RequestDetailResponse = {
  request: RequestRecord;
  primary_run: RecommendationRun | null;
  secondary_run: RecommendationRun | null;
  gap_analysis: GapAnalysis | null;
  feedback_events: FeedbackEvent[];
  request_solution_links: RequestSolutionLink[];
};

export type FeedbackResponse = {
  request: RequestRecord;
  run: RecommendationRun | null;
  message: string;
};
