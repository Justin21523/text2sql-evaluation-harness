import { useTranslation } from 'react-i18next';
import { useMutation, useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { text2sqlApi } from '../api/text2sqlApi';
import { EChart } from '../components/charts/EChart';
import { MatrixHeatmap, SimpleBarChart } from '../components/charts/AnalysisCharts';
import { ConfigViewer } from '../components/common/ConfigViewer';
import { EvaluationRunForm } from '../components/experiments/EvaluationRunForm';
import { RunTable } from '../components/experiments/RunTable';
import { RunStatusCard } from '../components/experiments/RunStatusCard';
import { useBenchmarks } from '../hooks/useBenchmarks';
import { useEvaluationRuns } from '../hooks/useEvaluationRuns';

export function BenchmarkRunnerPage() {
  const { t } = useTranslation();
  const runs = useEvaluationRuns();
  const benchmarks = useBenchmarks();
  const [questionFilters, setQuestionFilters] = useState({ search: '', difficulty: '', tag: '', database_id: '' });
  const summary = useQuery({ queryKey: ['benchmark-summary', 'sample'], queryFn: () => text2sqlApi.benchmarkSummary('sample') });
  const validation = useQuery({ queryKey: ['benchmark-validation', 'sample'], queryFn: () => text2sqlApi.benchmarkValidation('sample') });
  const health = useQuery({ queryKey: ['benchmark-health', 'sample'], queryFn: () => text2sqlApi.benchmarkHealth('sample') });
  const coverage = useQuery({ queryKey: ['benchmark-coverage', 'sample'], queryFn: () => text2sqlApi.benchmarkCoverage('sample') });
  const questions = useQuery({ queryKey: ['benchmark-questions', questionFilters], queryFn: () => text2sqlApi.benchmarkQuestionsFiltered('sample', questionFilters) });
  const adapters = useQuery({ queryKey: ['adapter-status'], queryFn: text2sqlApi.adapterStatus, refetchInterval: 10000 });
  const upload = useMutation({ mutationFn: (file: File) => text2sqlApi.importCustomJsonl(file) });
  const latest = runs.data?.[0];
  return (
    <div className="grid gap-4">
      <h2 className="text-2xl font-semibold">{t('navigation.benchmarkRunner')}</h2>
      <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_420px]">
        <EvaluationRunForm />
        <aside className="grid content-start gap-4">
          <section className="app-card">
            <h3 className="mb-3 font-semibold">{t('runner.latestStatus')}</h3>
            {latest ? <RunStatusCard run={latest} /> : <ConfigViewer value={{ status: 'empty' }} />}
          </section>
          <section className="app-card">
            <h3 className="mb-3 font-semibold">{t('runner.recentRuns')}</h3>
            {runs.data && <RunTable runs={runs.data.slice(0, 5)} />}
          </section>
          <section className="app-card">
            <h3 className="mb-3 font-semibold">{t('adapters.status')}</h3>
            <ConfigViewer value={adapters.data || {}} />
          </section>
        </aside>
      </div>
      <section className="app-panel grid gap-4">
        <div>
          <h3 className="font-semibold">{t('datasets.management')}</h3>
          <p className="text-sm text-slate-400">{t('datasets.summary')} · {t('datasets.healthScore')}: {health.data ? health.data.gold_sql_health_score.toFixed(2) : '-'}</p>
        </div>
        <div className="grid gap-4 lg:grid-cols-3">
          <div className="app-card"><div className="text-sm text-slate-400">{t('benchmarks.benchmark')}</div><div className="text-2xl font-semibold">{benchmarks.data?.length || 0}</div></div>
          <div className="app-card"><div className="text-sm text-slate-400">{t('benchmarks.questions')}</div><div className="text-2xl font-semibold">{summary.data?.question_count || 0}</div></div>
          <div className="app-card"><div className="text-sm text-slate-400">{t('datasets.validation')}</div><div className="text-2xl font-semibold">{validation.data?.valid ? 'pass' : 'check'}</div></div>
        </div>
        <div className="grid gap-4 lg:grid-cols-3">
          <div className="chart-panel"><h3 className="mb-2 font-semibold">{t('benchmarks.difficulty')}</h3><EChart height={220} option={{ series: [{ type: 'pie', radius: ['40%', '70%'], data: Object.entries(summary.data?.difficulty_distribution || {}).map(([name, value]) => ({ name, value })) }] }} /></div>
          <div className="chart-panel"><h3 className="mb-2 font-semibold">{t('benchmarks.tags')}</h3><EChart height={220} option={{ series: [{ type: 'treemap', breadcrumb: { show: false }, data: Object.entries(summary.data?.tag_distribution || {}).map(([name, value]) => ({ name, value })) }] }} /></div>
          <div className="chart-panel"><h3 className="mb-2 font-semibold">{t('benchmarks.database')}</h3><EChart height={220} option={{ xAxis: { type: 'category', data: Object.keys(summary.data?.database_distribution || {}) }, yAxis: { type: 'value' }, series: [{ type: 'bar', data: Object.values(summary.data?.database_distribution || {}) }] }} /></div>
        </div>
        <div className="grid gap-4 lg:grid-cols-3">
          <SimpleBarChart title={t('coverage.sqlPatterns')} data={Object.entries(coverage.data?.sql_pattern_distribution || {}).map(([name, value]) => ({ name, value }))} />
          <SimpleBarChart title={t('coverage.complexity')} data={Object.entries(coverage.data?.gold_sql_complexity_distribution || {}).map(([name, value]) => ({ name, value }))} />
          <SimpleBarChart title={t('coverage.healthBreakdown')} data={Object.entries(coverage.data?.health_score_breakdown || {}).map(([name, value]) => ({ name, value }))} />
        </div>
        <div className="grid gap-4 lg:grid-cols-2">
          <MatrixHeatmap title={t('coverage.patternMatrix')} matrix={coverage.data?.sql_pattern_coverage_matrix} />
          <MatrixHeatmap title={t('coverage.schemaTagHeatmap')} matrix={coverage.data?.schema_table_tag_heatmap} />
        </div>
        <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_420px]">
          <section className="app-card">
            <h3 className="mb-3 font-semibold">{t('coverage.suggestions')}</h3>
            <div className="grid max-h-72 gap-2 overflow-auto">
              {coverage.data?.coverage_suggestions?.slice(0, 16).map((item) => <div key={`${item.type}-${item.name}`} className="rounded border border-slate-800 bg-slate-950/60 p-3 text-sm"><div className="font-mono text-cyan-100">{item.name}</div><p className="mt-1 text-slate-300">{item.suggested_question}</p><div className="mt-2 flex flex-wrap gap-1">{item.recommended_tags.map((tag) => <span key={tag} className="rounded bg-cyan-400/10 px-2 py-0.5 text-xs">{tag}</span>)}</div></div>)}
            </div>
          </section>
          <section className="app-card">
            <h3 className="mb-3 font-semibold">{t('coverage.readinessExplanation')}</h3>
            <ul className="grid gap-2 text-sm text-slate-300">{coverage.data?.readiness_score_explanation?.map((item) => <li key={item} className="rounded bg-slate-950/60 p-2">{item}</li>)}</ul>
          </section>
        </div>
        <div className="grid gap-4 lg:grid-cols-2">
          <ConfigViewer value={{ covered_tables: coverage.data?.covered_tables, uncovered_tables: coverage.data?.uncovered_tables }} />
          <ConfigViewer value={{ covered_columns: coverage.data?.covered_columns?.slice(0, 20), uncovered_columns: coverage.data?.uncovered_columns?.slice(0, 20) }} />
        </div>
        <div className="grid gap-3 lg:grid-cols-4">
          <input className="app-input" placeholder={t('common.search')} value={questionFilters.search} onChange={(event) => setQuestionFilters({ ...questionFilters, search: event.target.value })} />
          <input className="app-input" placeholder={t('benchmarks.difficulty')} value={questionFilters.difficulty} onChange={(event) => setQuestionFilters({ ...questionFilters, difficulty: event.target.value })} />
          <input className="app-input" placeholder={t('benchmarks.tags')} value={questionFilters.tag} onChange={(event) => setQuestionFilters({ ...questionFilters, tag: event.target.value })} />
          <input className="app-input" placeholder={t('benchmarks.database')} value={questionFilters.database_id} onChange={(event) => setQuestionFilters({ ...questionFilters, database_id: event.target.value })} />
        </div>
        <div className="overflow-auto rounded border border-slate-800">
          <table className="app-table min-w-[760px]">
            <thead><tr><th className="p-2">ID</th><th>{t('benchmarks.questions')}</th><th>{t('benchmarks.difficulty')}</th><th>{t('benchmarks.tags')}</th></tr></thead>
            <tbody>{questions.data?.slice(0, 20).map((q: any) => <tr key={q.question_id}><td className="p-2 font-mono text-xs">{q.question_id}</td><td>{q.question}</td><td>{q.difficulty}</td><td>{q.tags?.join(', ')}</td></tr>)}</tbody>
          </table>
        </div>
        <div className="grid gap-3 lg:grid-cols-2">
          <div>
          <h3 className="font-semibold">{t('datasets.importJsonl')}</h3>
          <input className="mt-3 text-sm" type="file" accept=".jsonl" onChange={(event) => event.target.files?.[0] && upload.mutate(event.target.files[0])} />
          <ConfigViewer value={upload.data || { spider: 'adapter placeholder', duckdb_text2sql_25k: 'adapter placeholder' }} />
          </div>
          <div>
            <h3 className="font-semibold">{t('datasets.validation')}</h3>
            <ConfigViewer value={validation.data?.results?.slice(0, 5) || []} />
          </div>
        </div>
      </section>
    </div>
  );
}
