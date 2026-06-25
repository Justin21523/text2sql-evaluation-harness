import { apiClient, authenticatedUrl } from './client';
import type { BadCase, Benchmark, BenchmarkCoverageAnalysis, BenchmarkSummary, CompareAnalysis, DeepHealthStatus, ErrorTaxonomyAnalysis, ImpactAnalysis, LlmEffectivenessAnalysis, Metric, ModelObservabilityAnalysis, Prediction, PromptTemplate, RegressionCompareResult, RegressionSuite, ReplayResult, ReportBuildRequest, ReportHistoryItem, Run, RunAnalysis, RunCompareItem, RunEvent, RunHistoryAnalysis, TableInfo, ValidationResponse } from './types';

export const text2sqlApi = {
  deepHealth: async () => (await apiClient.get<DeepHealthStatus>('/health/deep')).data,
  benchmarks: async () => (await apiClient.get<Benchmark[]>('/benchmarks')).data,
  createSample: async () => (await apiClient.post('/benchmarks/sample')).data,
  seedDemo: async (includeLlama = false) => (await apiClient.post('/demo/seed', null, { params: { include_llama: includeLlama } })).data,
  benchmarkSummary: async (benchmarkId: string) => (await apiClient.get<BenchmarkSummary>(`/benchmarks/${benchmarkId}/summary`)).data,
  benchmarkValidation: async (benchmarkId: string) => (await apiClient.get(`/benchmarks/${benchmarkId}/validate`)).data,
  benchmarkQuestions: async (benchmarkId: string) => (await apiClient.get(`/benchmarks/${benchmarkId}/questions`)).data,
  benchmarkQuestionsFiltered: async (benchmarkId: string, params: Record<string, string>) => (await apiClient.get(`/benchmarks/${benchmarkId}/questions`, { params })).data,
	  benchmarkHealth: async (benchmarkId: string) => (await apiClient.get(`/benchmarks/${benchmarkId}/health`)).data,
	  benchmarkCoverage: async (benchmarkId: string) => (await apiClient.get<BenchmarkCoverageAnalysis>(`/benchmarks/${benchmarkId}/coverage`)).data,
  importCustomJsonl: async (file: File) => {
    const form = new FormData();
    form.append('file', file);
    return (await apiClient.post('/benchmarks/custom-jsonl', form)).data;
  },
  templates: async () => (await apiClient.get<PromptTemplate[]>('/prompts/templates')).data,
  upsertTemplate: async (payload: { template_id: string; name: string; description: string; template_text: string; config: Record<string, unknown> }) =>
    (await apiClient.post<PromptTemplate>('/prompts/templates', payload)).data,
  templateYamlUrl: (templateId: string) => authenticatedUrl(`/prompts/templates/${templateId}/export.yaml`),
  templateVersions: async (templateId: string) => (await apiClient.get(`/prompts/templates/${templateId}/versions`)).data,
  duplicateTemplate: async (templateId: string) => (await apiClient.post(`/prompts/templates/${templateId}/duplicate`, {})).data,
  rollbackTemplate: async (templateId: string, version: number) => (await apiClient.post(`/prompts/templates/${templateId}/rollback`, null, { params: { version } })).data,
  lintTemplate: async (templateId: string) => (await apiClient.get(`/prompts/templates/${templateId}/lint`)).data,
  renderPrompt: async (payload: { template_id: string; question: string; database_id: string }) =>
    (await apiClient.post<{ prompt: string }>('/prompts/render', payload)).data,
  databases: async () => (await apiClient.get('/catalog/databases')).data,
  tables: async (databaseId = 'retail_sample') => (await apiClient.get<TableInfo[]>(`/catalog/databases/${databaseId}/tables`)).data,
  table: async (tableName: string) => (await apiClient.get<TableInfo>(`/catalog/tables/${tableName}`)).data,
  validateSql: async (sql: string, database_id = 'retail_sample') =>
    (await apiClient.post<ValidationResponse>('/sql/validate', { sql, database_id })).data,
  debugSql: async (sql: string, database_id = 'retail_sample') =>
    (await apiClient.post('/sql/debug', { sql, database_id })).data,
  runEvaluation: async (payload: {
    benchmark_id: string;
    template_id: string;
	    schema_retrieval_strategy: string;
	    generation_adapter: string;
	    limit: number;
	    self_correction?: boolean;
	  }) => (await apiClient.post('/evaluate/run', payload)).data,
	  runs: async () => (await apiClient.get<Run[]>('/runs')).data,
	  compareRuns: async (ids: string[]) => (await apiClient.get<RunCompareItem[]>('/runs/compare', { params: { ids: ids.join(',') } })).data,
	  compareAnalysis: async (ids: string[]) => (await apiClient.get<CompareAnalysis>('/runs/compare/analysis', { params: { ids: ids.join(',') } })).data,
	  runHistoryAnalysis: async (params?: { benchmark_id?: string; limit?: number; include_incomplete?: boolean }) => (await apiClient.get<RunHistoryAnalysis>('/analytics/runs/history', { params })).data,
	  errorTaxonomyAnalysis: async (params?: { run_ids?: string; benchmark_id?: string }) => (await apiClient.get<ErrorTaxonomyAnalysis>('/analytics/error-taxonomy', { params })).data,
	  impactAnalysis: async (runIds: string[]) => (await apiClient.get<ImpactAnalysis>('/analytics/impact', { params: { run_ids: runIds.join(',') } })).data,
	  modelObservability: async (runIds?: string[]) => (await apiClient.get<ModelObservabilityAnalysis>('/analytics/model-observability', { params: { run_ids: runIds?.join(',') || '' } })).data,
	  llmEffectiveness: async (runIds?: string[]) => (await apiClient.get<LlmEffectivenessAnalysis>('/analytics/llm-effectiveness', { params: { run_ids: runIds?.join(',') || '' } })).data,
	  runAblation: async (payload: { benchmark_id: string; template_ids: string[]; schema_retrieval_strategies: string[]; generation_adapter: string; limit: number; self_correction?: boolean }) =>
	    (await apiClient.post('/runs/ablation', payload)).data,
	  runExperimentMatrix: async (payload: { benchmark_ids: string[]; template_ids: string[]; schema_retrieval_strategies: string[]; generation_adapters: string[]; limit: number; self_correction?: boolean }) =>
	    (await apiClient.post('/experiments/matrix', payload)).data,
	  runEvents: async (runId: string) => (await apiClient.get<RunEvent[]>(`/runs/${runId}/events`)).data,
	  runProgress: async (runId: string) => (await apiClient.get<Run>(`/runs/${runId}/progress`)).data,
	  cancelRun: async (runId: string) => (await apiClient.post(`/runs/${runId}/cancel`)).data,
	  updateRunAnnotation: async (runId: string, annotation: string) => (await apiClient.patch<Run>(`/runs/${runId}/annotation`, { annotation })).data,
	  metrics: async (runId: string) => (await apiClient.get<Metric[]>(`/runs/${runId}/metrics`)).data,
	  runAnalysis: async (runId: string) => (await apiClient.get<RunAnalysis>(`/runs/${runId}/analysis`)).data,
  predictions: async (runId: string) => (await apiClient.get<Prediction[]>(`/runs/${runId}/predictions`)).data,
	  badCases: async (params?: { run_id?: string; case_type?: string; replay_status?: string; difficulty?: string; tag?: string; table?: string; semantic_error_type?: string }) => (await apiClient.get<BadCase[]>('/bad-cases', { params })).data,
  badCaseAnalytics: async () => (await apiClient.get('/bad-cases/analytics/summary')).data,
  reviewBadCase: async (caseId: string, payload: { review_status: string; notes: string; root_cause?: string }) => (await apiClient.patch(`/bad-cases/${caseId}/review`, payload)).data,
  markBadCaseRegression: async (caseId: string, payload: { is_regression: boolean; regression_suite_id?: string }) => (await apiClient.post(`/bad-cases/${caseId}/regression`, payload)).data,
  reviewedBadCasesCsvUrl: () => authenticatedUrl('/bad-cases/reviewed/export.csv'),
  replayBadCase: async (caseId: string) => (await apiClient.post<ReplayResult>(`/bad-cases/${caseId}/replay`)).data,
  metricDefinitions: async () => (await apiClient.get<Record<string, string>>('/metrics/definitions')).data,
  adapterStatus: async () => (await apiClient.get('/adapters/status')).data,
  reportMarkdownUrl: (runId: string) => authenticatedUrl(`/reports/runs/${runId}.md`),
  reportJsonUrl: (runId: string) => authenticatedUrl(`/reports/runs/${runId}.json`),
  predictionsCsvUrl: (runId: string) => authenticatedUrl(`/reports/runs/${runId}/predictions.csv`),
	  reportZipUrl: (runId: string) => authenticatedUrl(`/reports/runs/${runId}.zip`),
	  reportHistory: async () => (await apiClient.get<ReportHistoryItem[]>('/reports/history')).data,
	  reportHistoryDownloadUrl: (reportId: string) => authenticatedUrl(`/reports/history/${reportId}/download`),
	  regressionSuites: async () => (await apiClient.get<RegressionSuite[]>('/regression/suites')).data,
	  createRegressionSuite: async (payload: { name: string; description?: string; benchmark_id?: string; case_ids?: string[]; filters?: Record<string, string> }) => (await apiClient.post<RegressionSuite>('/regression/suites', payload)).data,
	  runRegressionSuite: async (suiteId: string, payload: { template_id: string; schema_retrieval_strategy: string; generation_adapter: string; self_correction?: boolean }) => (await apiClient.post(`/regression/suites/${suiteId}/run`, payload)).data,
	  compareRegressionSuite: async (suiteId: string, before: string, after: string) => (await apiClient.get<RegressionCompareResult>(`/regression/suites/${suiteId}/compare`, { params: { before, after } })).data
	  ,
	  buildReport: async (payload: ReportBuildRequest) => (await apiClient.post('/reports/build', payload, { responseType: payload.format === 'zip' ? 'blob' : 'text' })).data
	};
