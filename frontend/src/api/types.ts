export interface Benchmark {
  benchmark_id: string;
  name: string;
  source: string;
  license_note?: string;
}

export interface PromptTemplate {
  template_id: string;
  name: string;
  description: string;
  template_text: string;
  config?: Record<string, unknown>;
  version?: number;
}

export interface Run {
  run_id: string;
  benchmark_id: string;
  template_id: string;
  schema_retrieval_strategy: string;
  generation_adapter: string;
  status: string;
  started_at?: string;
  finished_at?: string;
  total_questions?: number;
  completed_questions?: number;
  failed_questions?: number;
  cancel_requested?: boolean;
  progress?: number;
  run_config?: Record<string, unknown>;
  error_message?: string;
  annotation?: string;
  annotation_updated_at?: string;
}

export interface Metric {
  metric_name: string;
  value: number;
}

export interface TableInfo {
  table_name: string;
  description: string;
  row_count: number;
  columns?: ColumnInfo[];
}

export interface ColumnInfo {
  column_name: string;
  data_type: string;
  description: string;
  sample_values?: unknown[];
}

export interface ValidationResponse {
  valid: boolean;
  status: string;
  errors: string[];
  blocked_rules: string[];
}

export interface BadCase {
  case_id: string;
  run_id: string;
  question_id: string;
  case_type: string;
  description: string;
  prompt_text: string;
  generated_sql: string;
  gold_sql: string;
  error_message: string;
  replay_status: string;
  review_status?: string;
  notes?: string;
  root_cause?: string;
  review_history?: Array<Record<string, string>>;
  is_regression?: boolean;
  regression_suite_id?: string;
  difficulty?: string;
  tags?: string[];
  retrieved_tables?: string[];
}

export interface Prediction {
  prediction_id: string;
  run_id: string;
  question_id: string;
  question: string;
  gold_sql: string;
  generated_sql: string;
  validation_status: string;
  validation_errors: string[];
  execution_status: string;
  latency_ms: number;
  prompt_text: string;
  retrieved_tables: string[];
  retrieved_columns: string[];
  error_type: string;
  execution_error: string;
  generated_result_preview?: unknown[][];
  gold_result_preview?: unknown[][];
  generated_row_count?: number;
  gold_row_count?: number;
  mismatch_reason?: string;
  adapter_latency_ms?: number;
  raw_response_preview?: string;
  sanitized_response?: string;
  token_usage?: Record<string, unknown>;
  cost_estimate?: number;
  adapter_config?: Record<string, unknown>;
  attempt_index?: number;
  correction_used?: boolean;
  correction_reason?: string;
  semantic_error?: { semantic_error_type?: string; details?: string[] };
  difficulty: string;
  tags: string[];
}

export interface ReplayResult {
  case_id: string;
  replay_status: string;
  execution_status: string;
  error?: string;
}

export interface RunCompareItem {
  run_id: string;
  run: Run;
  metrics: Metric[];
  metric_map: Record<string, number>;
  bad_case_count: number;
  rank_label: 'best' | 'worst' | 'middle';
}

export interface BenchmarkSummary {
  benchmark_id: string;
  question_count: number;
  difficulty_distribution: Record<string, number>;
  tag_distribution: Record<string, number>;
  database_distribution: Record<string, number>;
}

export interface RunEvent {
  event_id: string;
  run_id: string;
  event_type: string;
  message: string;
  created_at: string;
}

export interface RunAnalysis {
  run: Run;
  metrics_map: Record<string, number>;
  kpis: Record<string, number>;
  distributions: Record<string, Record<string, number>>;
  distribution_details?: Record<string, Array<{ name: string; value: number; sample_question_ids?: string[] }>>;
  adapter_observability?: Record<string, unknown>;
  latency: {
    avg: number;
    p50: number;
    p90: number;
    p95: number;
    min: number;
    max: number;
    histogram: Array<{ bucket: string; count: number }>;
  };
  groups: Record<string, Array<{ name: string; total: number; accuracy: number; sample_question_ids?: string[] }>>;
  scatter: Array<{
    question_id: string;
    prediction_id?: string;
    run_id?: string;
    question?: string;
    latency_ms: number;
    correct: boolean;
    error_type: string;
    difficulty: string;
    correction_used: boolean;
  }>;
}

export interface CompareAnalysis {
  runs: RunAnalysis[];
  comparison: RunCompareItem[];
  heatmap: Array<{
    run_id: string;
    template_id: string;
    retrieval: string;
    adapter: string;
    execution_accuracy: number;
    valid_sql_rate: number;
    avg_latency: number;
    bad_case_count: number;
  }>;
}

export interface RunHistoryAnalysis {
  runs: Array<Record<string, unknown>>;
}

export interface ErrorTaxonomyAnalysis {
  error_by_difficulty: { x: string[]; y: string[]; data: number[][] };
  error_by_tag: { x: string[]; y: string[]; data: number[][] };
  error_by_retrieval: { x: string[]; y: string[]; data: number[][] };
  semantic_error_breakdown: { x: string[]; y: string[]; data: number[][] };
  top_failed_tables: Array<{ name: string; value: number }>;
  top_failed_columns: Array<{ name: string; value: number }>;
  schema_linking_miss_analysis: Array<Record<string, unknown>>;
}

export interface ImpactAnalysis {
  prompt_template_ranking: Array<Record<string, string | number>>;
  retrieval_strategy_ranking: Array<Record<string, string | number>>;
  adapter_ranking: Array<Record<string, string | number>>;
  self_correction_comparison: Array<Record<string, string | number>>;
  accuracy_waterfall: Array<Record<string, string | number>>;
  pareto: Array<Record<string, string | number>>;
}

export interface BenchmarkCoverageAnalysis extends BenchmarkSummary {
  gold_sql_complexity_distribution: Record<string, number>;
  sql_pattern_distribution: Record<string, number>;
  covered_tables: string[];
  uncovered_tables: string[];
  covered_columns: string[];
  uncovered_columns: string[];
  health_score_breakdown: Record<string, number>;
  coverage_suggestions?: Array<{ type: string; name: string; suggested_question: string; recommended_tags: string[] }>;
  sql_pattern_coverage_matrix?: { x: string[]; y: string[]; data: number[][] };
  schema_table_tag_heatmap?: { x: string[]; y: string[]; data: number[][] };
  gold_sql_complexity_drilldown?: Array<Record<string, unknown>>;
  readiness_score_explanation?: string[];
}

export interface ReportBuildRequest {
  run_ids: string[];
  chart_ids: string[];
  include_sections: string[];
  format: 'html' | 'markdown' | 'zip';
}

export interface ModelObservabilityAnalysis {
  runs: Array<Record<string, string | number | boolean | object>>;
  health_timeline?: Array<Record<string, string | number | boolean | object>>;
  adapter_config_diff?: Array<Record<string, string | number | boolean | object>>;
}

export interface DeepHealthStatus {
  status: string;
  checks: Array<{ name: string; ok: boolean; error?: string; count?: number; path?: string; detail?: unknown }>;
}

export interface LlmEffectivenessAnalysis {
  runs: Array<Record<string, unknown>>;
  best_run_id: string;
  summary: Record<string, number>;
  examples: Record<string, Array<Record<string, unknown>>>;
  pareto: Array<Record<string, unknown>>;
}

export interface ReportHistoryItem {
  report_id: string;
  run_ids: string[];
  format: string;
  sections: string[];
  chart_ids: string[];
  output_path: string;
  created_at: string;
  download_url: string;
}

export interface RegressionSuite {
  suite_id: string;
  name: string;
  description: string;
  benchmark_id: string;
  case_ids: string[];
  case_count: number;
  created_at: string;
}

export interface RegressionCompareResult {
  suite_id: string;
  before: string;
  after: string;
  fixed: string[];
  still_failing: string[];
  newly_broken: string[];
}
