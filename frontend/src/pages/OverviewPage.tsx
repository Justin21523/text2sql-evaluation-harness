import { useTranslation } from 'react-i18next';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { useState } from 'react';
import { text2sqlApi } from '../api/text2sqlApi';
import { ErrorTreemap, LatencyHistogram, TrendLineChart } from '../components/charts/AnalysisCharts';
import { DiagnosticsDrawer } from '../components/common/DiagnosticsDrawer';
import { SkeletonPanel } from '../components/common/LoadingState';
import { MetricCard } from '../components/common/MetricCard';
import { useBenchmarks } from '../hooks/useBenchmarks';
import { useEvaluationRuns } from '../hooks/useEvaluationRuns';

export function OverviewPage() {
  const { t } = useTranslation();
  const queryClient = useQueryClient();
  const [limit, setLimit] = useState(20);
  const [annotation, setAnnotation] = useState('');
  const benchmarks = useBenchmarks();
  const runs = useEvaluationRuns();
  const adapters = useQuery({ queryKey: ['adapter-status'], queryFn: text2sqlApi.adapterStatus });
  const deepHealth = useQuery({ queryKey: ['deep-health'], queryFn: text2sqlApi.deepHealth });
  const health = useQuery({ queryKey: ['benchmark-health', 'sample'], queryFn: () => text2sqlApi.benchmarkHealth('sample') });
  const latest = runs.data?.[0];
  const analysis = useQuery({ queryKey: ['run-analysis', latest?.run_id], queryFn: () => text2sqlApi.runAnalysis(latest?.run_id || ''), enabled: Boolean(latest?.run_id) });
  const history = useQuery({ queryKey: ['run-history', limit], queryFn: () => text2sqlApi.runHistoryAnalysis({ limit }) });
  const llm = useQuery({ queryKey: ['llm-effectiveness-overview'], queryFn: () => text2sqlApi.llmEffectiveness() });
  const annotate = useMutation({
    mutationFn: () => text2sqlApi.updateRunAnnotation(latest?.run_id || '', annotation),
    onSuccess: () => {
      setAnnotation('');
      void queryClient.invalidateQueries({ queryKey: ['runs'] });
      void queryClient.invalidateQueries({ queryKey: ['run-history'] });
    }
  });
  const seedDemo = useMutation({
    mutationFn: () => text2sqlApi.seedDemo(false),
    onSuccess: () => {
      void queryClient.invalidateQueries();
    }
  });
  const regressionRows = (history.data?.runs || []).filter((row) => Array.isArray(row.regression_flags) && row.regression_flags.length);
  const needsDemoData = !benchmarks.isLoading && !runs.isLoading && (!(benchmarks.data?.length) || !(runs.data?.length));
  return (
    <div className="grid gap-5">
      {needsDemoData ? (
        <section className="app-panel border-cyan-300/30 bg-cyan-400/5 p-6">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h3 className="text-lg font-semibold text-cyan-50">{t('demo.emptyTitle')}</h3>
              <p className="mt-1 text-sm text-slate-300">{t('demo.emptyDescription')}</p>
            </div>
            <button className="app-button-primary" disabled={seedDemo.isPending} onClick={() => seedDemo.mutate()}>
              {seedDemo.isPending ? t('demo.initializing') : t('demo.initialize')}
            </button>
          </div>
          {seedDemo.isError ? <p className="mt-3 text-sm text-rose-200">{t('demo.initializeFailed')}</p> : null}
        </section>
      ) : null}
      <section className="app-panel p-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-semibold text-cyan-50">{t('app.title')}</h2>
            <p className="mt-1 text-sm text-amber-300">{t('app.warning')}</p>
          </div>
          <div className="flex gap-2">
            <Link className="app-button-primary" to="/runner">{t('common.run')}</Link>
            <Link className="app-button-secondary" to="/ablation">{t('common.compare')}</Link>
          </div>
        </div>
      </section>
      <section className="grid gap-4 lg:grid-cols-3">
        <div className="app-card">
          <div className="text-sm text-slate-400">{t('overview.readiness')}</div>
          <div className="mt-2 text-3xl font-semibold text-cyan-50">{deepHealth.data?.status || '-'}</div>
          <p className="mt-2 text-sm text-slate-400">{t('deployment.readinessHint')}</p>
          <div className="mt-4 grid grid-cols-2 gap-2 text-sm">
            <span>{t('benchmarks.benchmark')}: {benchmarks.data?.length ?? 0}</span>
            <span>{t('adapters.llama')}: {adapters.data?.llama_cpp?.available ? 'online' : 'offline'}</span>
          </div>
        </div>
        <div className="app-card">
          <div className="text-sm text-slate-400">{t('overview.evaluationQuality')}</div>
          <div className="mt-2 text-3xl font-semibold text-cyan-50">{analysis.data ? analysis.data.kpis.execution_accuracy.toFixed(3) : '-'}</div>
          <p className="mt-2 text-sm text-slate-400">{t('status.latestRun')}: {latest?.run_id ?? '-'}</p>
          <Link className="mt-3 inline-block text-sm text-cyan-300 underline" to="/results">{t('navigation.evaluationResults')}</Link>
        </div>
        <div className="app-card">
          <div className="text-sm text-slate-400">{t('overview.llmEffectiveness')}</div>
          <div className="mt-2 text-3xl font-semibold text-cyan-50">{Number(llm.data?.summary?.avg_execution_accuracy || 0).toFixed(3)}</div>
          <p className="mt-2 text-sm text-slate-400">{t('llm.parseFailureRate')}: {Number(llm.data?.summary?.avg_parse_failure_rate || 0).toFixed(3)}</p>
          <Link className="mt-3 inline-block text-sm text-cyan-300 underline" to="/observability">{t('navigation.modelObservability')}</Link>
        </div>
      </section>
      {runs.isLoading || history.isLoading ? <SkeletonPanel rows={4} /> : null}
      <section className="grid gap-4 xl:grid-cols-2">
        <LatencyHistogram analysis={analysis.data} />
        <ErrorTreemap analysis={analysis.data} />
      </section>
      <section className="grid gap-4 xl:grid-cols-2">
        <div className="chart-panel">
          <div className="mb-3 flex items-center justify-between"><h3 className="font-semibold">{t('analytics.trends.quality')}</h3><select className="app-input w-fit py-1 text-sm" value={limit} onChange={(event) => setLimit(Number(event.target.value))}><option value={10}>10</option><option value={20}>20</option><option value={50}>50</option></select></div>
          <TrendLineChart title="" data={history.data?.runs} keys={['execution_accuracy', 'valid_sql_rate', 'correction_rate']} />
        </div>
        <TrendLineChart title={t('analytics.trends.latency')} data={history.data?.runs} keys={['latency_p50', 'latency_p95', 'bad_case_count']} />
      </section>
      {!!regressionRows.length && <section className="app-panel border-amber-300/30 bg-amber-400/5"><h3 className="mb-2 font-semibold text-amber-200">{t('runs.regressionAlerts')}</h3><div className="grid gap-2 text-sm">{regressionRows.map((row) => <div key={String(row.run_id)} className="rounded bg-slate-950/70 p-2"><span className="font-mono">{String(row.run_id)}</span> · {(row.regression_flags as string[]).join(', ')}</div>)}</div></section>}
      <section className="app-panel">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-3"><h3 className="font-semibold">{t('runs.history')}</h3><span className="text-sm text-slate-400">{t('runs.bestWorstMarkers')}</span></div>
        <div className="overflow-auto"><table className="app-table min-w-[860px]"><thead><tr><th className="p-2">Run</th><th>Marker</th><th>Accuracy</th><th>p95</th><th>Flags</th><th>Annotation</th></tr></thead><tbody>{history.data?.runs?.map((row) => <tr key={String(row.run_id)}><td className="p-2 font-mono text-xs">{String(row.run_id)}</td><td>{String(row.rank_marker || '')}</td><td>{Number(row.execution_accuracy || 0).toFixed(3)}</td><td>{Number(row.latency_p95 || 0).toFixed(1)}</td><td>{Array.isArray(row.regression_flags) ? row.regression_flags.join(', ') : ''}</td><td>{String(row.annotation || '')}</td></tr>)}</tbody></table></div>
        {latest && <div className="mt-4 flex flex-wrap gap-2"><input className="app-input flex-1" placeholder={t('runs.annotationPlaceholder')} value={annotation} onChange={(event) => setAnnotation(event.target.value)} /><button className="app-button-primary" onClick={() => annotate.mutate()}>{t('runs.saveAnnotation')}</button></div>}
      </section>
      <DiagnosticsDrawer title={t('diagnostics.title')} value={{ latest, benchmark_health: health.data, adapters: adapters.data, deep_health: deepHealth.data }} />
    </div>
  );
}
