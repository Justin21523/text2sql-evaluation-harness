CREATE TABLE IF NOT EXISTS benchmarks (
  benchmark_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  source TEXT NOT NULL,
  license_note TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS databases (
  database_id TEXT PRIMARY KEY,
  benchmark_id TEXT,
  name TEXT NOT NULL,
  description TEXT,
  FOREIGN KEY (benchmark_id) REFERENCES benchmarks(benchmark_id)
);

CREATE TABLE IF NOT EXISTS tables (
  table_id TEXT PRIMARY KEY,
  database_id TEXT NOT NULL,
  table_name TEXT NOT NULL,
  description TEXT,
  row_count INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS columns (
  column_id TEXT PRIMARY KEY,
  table_id TEXT NOT NULL,
  column_name TEXT NOT NULL,
  data_type TEXT NOT NULL,
  description TEXT,
  sample_values_json TEXT DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS questions (
  question_id TEXT PRIMARY KEY,
  benchmark_id TEXT NOT NULL,
  database_id TEXT NOT NULL,
  question TEXT NOT NULL,
  gold_sql TEXT NOT NULL,
  difficulty TEXT,
  tags_json TEXT DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS prompt_templates (
  template_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  description TEXT,
  template_text TEXT NOT NULL,
  config_json TEXT DEFAULT '{}'
);

ALTER TABLE prompt_templates ADD COLUMN IF NOT EXISTS version INTEGER DEFAULT 1;
ALTER TABLE prompt_templates ADD COLUMN IF NOT EXISTS created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;
ALTER TABLE prompt_templates ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;

CREATE TABLE IF NOT EXISTS prompt_template_versions (
  version_id TEXT PRIMARY KEY,
  template_id TEXT NOT NULL,
  version INTEGER NOT NULL,
  name TEXT NOT NULL,
  description TEXT,
  template_text TEXT NOT NULL,
  config_json TEXT DEFAULT '{}',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS evaluation_runs (
  run_id TEXT PRIMARY KEY,
  benchmark_id TEXT NOT NULL,
  template_id TEXT NOT NULL,
  schema_retrieval_strategy TEXT NOT NULL,
  generation_adapter TEXT NOT NULL,
  status TEXT NOT NULL,
  started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  finished_at TIMESTAMP
);

ALTER TABLE evaluation_runs ADD COLUMN IF NOT EXISTS total_questions INTEGER DEFAULT 0;
ALTER TABLE evaluation_runs ADD COLUMN IF NOT EXISTS completed_questions INTEGER DEFAULT 0;
ALTER TABLE evaluation_runs ADD COLUMN IF NOT EXISTS failed_questions INTEGER DEFAULT 0;
ALTER TABLE evaluation_runs ADD COLUMN IF NOT EXISTS cancel_requested BOOLEAN DEFAULT FALSE;
ALTER TABLE evaluation_runs ADD COLUMN IF NOT EXISTS run_config_json TEXT DEFAULT '{}';
ALTER TABLE evaluation_runs ADD COLUMN IF NOT EXISTS error_message TEXT DEFAULT '';
ALTER TABLE evaluation_runs ADD COLUMN IF NOT EXISTS annotation TEXT DEFAULT '';
ALTER TABLE evaluation_runs ADD COLUMN IF NOT EXISTS annotation_updated_at TIMESTAMP;

CREATE TABLE IF NOT EXISTS predictions (
  prediction_id TEXT PRIMARY KEY,
  run_id TEXT NOT NULL,
  question_id TEXT NOT NULL,
  generated_sql TEXT NOT NULL,
  validation_status TEXT NOT NULL,
  validation_errors_json TEXT DEFAULT '[]',
  execution_status TEXT NOT NULL,
  execution_result_hash TEXT,
  latency_ms DOUBLE DEFAULT 0
);

ALTER TABLE predictions ADD COLUMN IF NOT EXISTS prompt_text TEXT DEFAULT '';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS retrieved_tables_json TEXT DEFAULT '[]';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS retrieved_columns_json TEXT DEFAULT '[]';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS error_type TEXT DEFAULT '';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS execution_error TEXT DEFAULT '';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS generated_result_json TEXT DEFAULT '[]';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS gold_result_json TEXT DEFAULT '[]';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS generated_row_count INTEGER DEFAULT 0;
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS gold_row_count INTEGER DEFAULT 0;
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS mismatch_reason TEXT DEFAULT '';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS adapter_latency_ms DOUBLE DEFAULT 0;
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS raw_response_preview TEXT DEFAULT '';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS sanitized_response TEXT DEFAULT '';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS token_usage_json TEXT DEFAULT '{}';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS cost_estimate DOUBLE DEFAULT 0;
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS adapter_config_json TEXT DEFAULT '{}';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS attempt_index INTEGER DEFAULT 0;
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS correction_used BOOLEAN DEFAULT FALSE;
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS correction_reason TEXT DEFAULT '';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS parent_prediction_id TEXT DEFAULT '';
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS semantic_error_json TEXT DEFAULT '{}';

CREATE TABLE IF NOT EXISTS run_events (
  event_id TEXT PRIMARY KEY,
  run_id TEXT NOT NULL,
  event_type TEXT NOT NULL,
  message TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS experiment_matrices (
  matrix_id TEXT PRIMARY KEY,
  config_json TEXT NOT NULL,
  run_ids_json TEXT DEFAULT '[]',
  status TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS metrics (
  run_id TEXT NOT NULL,
  metric_name TEXT NOT NULL,
  value DOUBLE NOT NULL
);

CREATE TABLE IF NOT EXISTS bad_cases (
  case_id TEXT PRIMARY KEY,
  run_id TEXT NOT NULL,
  question_id TEXT NOT NULL,
  case_type TEXT NOT NULL,
  description TEXT,
  prompt_text TEXT,
  generated_sql TEXT,
  gold_sql TEXT,
  error_message TEXT,
  replay_status TEXT DEFAULT 'pending'
);

ALTER TABLE bad_cases ADD COLUMN IF NOT EXISTS review_status TEXT DEFAULT 'open';
ALTER TABLE bad_cases ADD COLUMN IF NOT EXISTS notes TEXT DEFAULT '';
ALTER TABLE bad_cases ADD COLUMN IF NOT EXISTS root_cause TEXT DEFAULT '';
ALTER TABLE bad_cases ADD COLUMN IF NOT EXISTS review_history_json TEXT DEFAULT '[]';
ALTER TABLE bad_cases ADD COLUMN IF NOT EXISTS is_regression BOOLEAN DEFAULT FALSE;
ALTER TABLE bad_cases ADD COLUMN IF NOT EXISTS regression_suite_id TEXT DEFAULT '';

CREATE TABLE IF NOT EXISTS regression_suites (
  suite_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  description TEXT DEFAULT '',
  benchmark_id TEXT DEFAULT '',
  case_ids_json TEXT DEFAULT '[]',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS report_history (
  report_id TEXT PRIMARY KEY,
  run_ids_json TEXT DEFAULT '[]',
  format TEXT NOT NULL,
  sections_json TEXT DEFAULT '[]',
  chart_ids_json TEXT DEFAULT '[]',
  output_path TEXT DEFAULT '',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
