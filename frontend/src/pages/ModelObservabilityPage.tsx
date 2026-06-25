import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { text2sqlApi } from '../api/text2sqlApi';
import { SimpleBarChart, TrendLineChart } from '../components/charts/AnalysisCharts';
import { ConfigViewer } from '../components/common/ConfigViewer';
import { DiagnosticsDrawer } from '../components/common/DiagnosticsDrawer';
import { MetricCard } from '../components/common/MetricCard';

export function ModelObservabilityPage() {
  const { t } = useTranslation();
  const observability = useQuery({ queryKey: ['model-observability'], queryFn: () => text2sqlApi.modelObservability() });
  const effectiveness = useQuery({ queryKey: ['llm-effectiveness'], queryFn: () => text2sqlApi.llmEffectiveness() });
  const rows = observability.data?.runs || [];
  const llmRows = effectiveness.data?.runs || [];
  const parseExamples = rows.flatMap((row) => (Array.isArray(row.parse_failure_examples) ? row.parse_failure_examples : []) as Array<Record<string, unknown>>);
  const extractionExamples = rows.flatMap((row) => (Array.isArray(row.sql_extraction_failure_examples) ? row.sql_extraction_failure_examples : []) as Array<Record<string, unknown>>);
  const timeoutRows = rows.flatMap((row) => (Array.isArray(row.timeout_retry_details) ? row.timeout_retry_details : []) as Array<Record<string, unknown>>);
  const totalCost = rows.reduce((sum, row) => sum + Number(row.cost_estimate || 0), 0);
  const avgFailure = rows.reduce((sum, row) => sum + Number(row.generation_error_rate || 0), 0) / (rows.length || 1);
  return (
    <div className="grid gap-4">
      <h2 className="text-2xl font-semibold">{t('navigation.modelObservability')}</h2>
      <section className="grid gap-4 md:grid-cols-4">
        <MetricCard label={t('observability.runs')} value={rows.length} />
        <MetricCard label={t('observability.generationErrorRate')} value={avgFailure.toFixed(3)} />
        <MetricCard label={t('observability.totalCost')} value={totalCost.toFixed(4)} />
        <MetricCard label={t('observability.timeoutCount')} value={rows.reduce((sum, row) => sum + Number(row.timeout_count || 0), 0)} />
      </section>
      <section className="grid gap-4 md:grid-cols-4">
        <MetricCard label={t('llm.bestRun')} value={effectiveness.data?.best_run_id || '-'} />
        <MetricCard label={t('llm.avgAccuracy')} value={Number(effectiveness.data?.summary?.avg_execution_accuracy || 0).toFixed(3)} />
        <MetricCard label={t('llm.parseFailureRate')} value={Number(effectiveness.data?.summary?.avg_parse_failure_rate || 0).toFixed(3)} />
        <MetricCard label={t('llm.repairSuccessRate')} value={Number(effectiveness.data?.summary?.avg_repair_success_rate || 0).toFixed(3)} />
      </section>
      <section className="grid gap-4 xl:grid-cols-2">
        <SimpleBarChart title={t('observability.adapterLatencyP95')} data={rows.map((row) => ({ name: String(row.run_id).slice(-6), value: Number(row.adapter_latency_p95 || 0) }))} />
        <SimpleBarChart title={t('observability.extractionFailureRate')} data={rows.map((row) => ({ name: String(row.run_id).slice(-6), value: Number(row.sql_extraction_failure_rate || 0) }))} />
      </section>
      <section className="grid gap-4 xl:grid-cols-2">
        <TrendLineChart title={t('observability.healthTimeline')} data={observability.data?.health_timeline?.map((row, index) => ({ ...row, health_score: row.health === 'healthy' ? 1 : 0, index }))} keys={['health_score']} />
        <SimpleBarChart title={t('observability.tokenCost')} data={rows.map((row) => ({ name: String(row.run_id).slice(-6), value: Number(row.token_usage_total || 0) + Number(row.cost_estimate || 0) }))} />
      </section>
      <section className="grid gap-4 xl:grid-cols-2">
        <SimpleBarChart title={t('llm.accuracyByRun')} data={llmRows.map((row) => ({ name: String(row.run_id).slice(-6), value: Number(row.execution_accuracy || 0) }))} />
        <SimpleBarChart title={t('llm.parseFailuresByRun')} data={llmRows.map((row) => ({ name: String(row.run_id).slice(-6), value: Number(row.parse_failure_rate || 0) }))} />
      </section>
      <section className="grid gap-4 xl:grid-cols-3">
        <div className="app-panel"><h3 className="mb-3 font-semibold">{t('observability.parseFailures')}</h3><div className="grid gap-2 text-xs">{parseExamples.slice(0, 8).map((item, index) => <div key={index} className="rounded bg-slate-950/70 p-2"><span className="font-mono">{String(item.question_id)}</span><p className="mt-1 text-slate-400">{String(item.raw_response_preview || '').slice(0, 180)}</p></div>)}</div></div>
        <div className="app-panel"><h3 className="mb-3 font-semibold">{t('observability.extractionFailures')}</h3><div className="grid gap-2 text-xs">{extractionExamples.slice(0, 8).map((item, index) => <div key={index} className="rounded bg-slate-950/70 p-2"><span className="font-mono">{String(item.question_id)}</span><p className="mt-1 text-slate-400">{String(item.raw_response_preview || '').slice(0, 180)}</p></div>)}</div></div>
        <div className="app-panel"><h3 className="mb-3 font-semibold">{t('observability.timeoutRetryDetails')}</h3><div className="grid gap-2 text-xs">{timeoutRows.slice(0, 8).map((item, index) => <div key={index} className="rounded bg-slate-950/70 p-2"><span className="font-mono">{String(item.question_id)}</span><p className="mt-1 text-slate-400">{String(item.execution_error || '')}</p></div>)}</div></div>
      </section>
      <section className="grid gap-4 xl:grid-cols-3">
        {Object.entries(effectiveness.data?.examples || {}).map(([name, items]) => <div key={name} className="app-panel"><h3 className="mb-3 font-semibold">{name}</h3><div className="grid gap-2 text-xs">{items.slice(0, 5).map((item, index) => <div key={index} className="rounded bg-slate-950/70 p-2"><span className="font-mono">{String(item.question_id || item.run_id || index)}</span><p className="mt-1 text-slate-400">{String(item.raw_response_preview || item.sanitized_response || item.correction_reason || '').slice(0, 180)}</p></div>)}</div></div>)}
      </section>
      <DiagnosticsDrawer title={t('observability.configDiff')} value={observability.data?.adapter_config_diff || []} />
      <DiagnosticsDrawer title={t('observability.raw')} value={{ observability: rows, effectiveness: effectiveness.data }} />
    </div>
  );
}
