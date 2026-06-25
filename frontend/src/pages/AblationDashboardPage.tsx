import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useMemo, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { text2sqlApi } from '../api/text2sqlApi';
import { CompareHeatmap, CompareScatter, SimpleBarChart } from '../components/charts/AnalysisCharts';
import { EChart } from '../components/charts/EChart';
import { MetricCard } from '../components/common/MetricCard';
import { StatusBadge } from '../components/common/StatusBadge';
import { useEvaluationRuns } from '../hooks/useEvaluationRuns';

export function AblationDashboardPage() {
  const { t } = useTranslation();
  const queryClient = useQueryClient();
  const runs = useEvaluationRuns();
  const [selected, setSelected] = useState<string[]>([]);
  const [matrix, setMatrix] = useState({
    template_ids: ['schema_only', 'schema_with_descriptions'],
    schema_retrieval_strategies: ['keyword', 'table_keyword', 'column_keyword', 'mock_embedding'],
    generation_adapters: ['mock'],
    self_correction: false,
    limit: 20
  });
  const selectedIds = selected.length ? selected : (runs.data || []).slice(0, 4).map((run) => run.run_id);
  const compare = useQuery({ queryKey: ['run-compare', selectedIds], queryFn: () => text2sqlApi.compareRuns(selectedIds), enabled: selectedIds.length > 0 });
  const compareAnalysis = useQuery({ queryKey: ['run-compare-analysis', selectedIds], queryFn: () => text2sqlApi.compareAnalysis(selectedIds), enabled: selectedIds.length > 0 });
  const impact = useQuery({ queryKey: ['impact-analysis', selectedIds], queryFn: () => text2sqlApi.impactAnalysis(selectedIds), enabled: selectedIds.length > 0 });
  const ablation = useMutation({
    mutationFn: () => text2sqlApi.runExperimentMatrix({
      benchmark_ids: ['sample'],
      template_ids: matrix.template_ids,
      schema_retrieval_strategies: matrix.schema_retrieval_strategies,
      generation_adapters: matrix.generation_adapters,
      limit: matrix.limit,
      self_correction: matrix.self_correction
    }),
    onSuccess: () => void queryClient.invalidateQueries({ queryKey: ['runs'] })
  });
  const toggle = (key: 'template_ids' | 'schema_retrieval_strategies' | 'generation_adapters', value: string) => {
    setMatrix((current) => {
      const values = current[key];
      const next = values.includes(value) ? values.filter((item) => item !== value) : [...values, value];
      return { ...current, [key]: next.length ? next : values };
    });
  };
  const chartData = useMemo(() => (compare.data || []).map((item) => ({
    run_id: item.run_id.slice(-6),
    accuracy: item.metric_map.execution_accuracy || 0,
    valid_sql: item.metric_map.valid_sql_rate || 0,
    latency: item.metric_map.latency || 0,
	    bad_cases: item.bad_case_count
	  })), [compare.data]);
  const latencyValues = chartData.map((d) => d.latency || 0).filter(Boolean);
  return (
    <div className="grid gap-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
	        <div>
	          <h2 className="text-2xl font-semibold">{t('navigation.ablationDashboard')}</h2>
	          <p className="text-sm text-slate-400">{t('ablation.selectedRuns')}: {selectedIds.length}</p>
	        </div>
        <button className="app-button-primary" onClick={() => ablation.mutate()}>{t('ablation.runMatrix')}</button>
      </div>
      <section className="app-panel grid gap-3 lg:grid-cols-4">
	        <div>
	          <h3 className="mb-2 text-sm font-semibold">{t('prompts.template')}</h3>
	          {['schema_only', 'schema_with_descriptions', 'schema_with_sample_rows', 'few_shot'].map((item) => (
	            <label key={item} className="mb-2 flex items-center gap-2 text-sm"><input type="checkbox" checked={matrix.template_ids.includes(item)} onChange={() => toggle('template_ids', item)} />{item}</label>
	          ))}
	        </div>
	        <div>
	          <h3 className="mb-2 text-sm font-semibold">{t('forms.strategy')}</h3>
	          {['keyword', 'table_keyword', 'column_keyword', 'mock_embedding'].map((item) => (
	            <label key={item} className="mb-2 flex items-center gap-2 text-sm"><input type="checkbox" checked={matrix.schema_retrieval_strategies.includes(item)} onChange={() => toggle('schema_retrieval_strategies', item)} />{item}</label>
	          ))}
	        </div>
	        <div>
	          <h3 className="mb-2 text-sm font-semibold">{t('forms.adapter')}</h3>
	          {['mock', 'llama_cpp', 'openai_compatible'].map((item) => (
	            <label key={item} className="mb-2 flex items-center gap-2 text-sm"><input type="checkbox" checked={matrix.generation_adapters.includes(item)} onChange={() => toggle('generation_adapters', item)} />{item}</label>
	          ))}
	        </div>
	        <div className="grid content-start gap-3">
	          <label className="grid gap-1 text-sm">{t('forms.sampleSize')}<input className="app-input" type="number" min={1} max={500} value={matrix.limit} onChange={(event) => setMatrix({ ...matrix, limit: Number(event.target.value) })} /></label>
	          <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={matrix.self_correction} onChange={(event) => setMatrix({ ...matrix, self_correction: event.target.checked })} />{t('runner.selfCorrection')}</label>
	        </div>
	      </section>
      <section className="grid gap-4 md:grid-cols-4">
        <MetricCard label={t('metrics.executionAccuracy')} value={Math.max(...chartData.map((d) => d.accuracy), 0).toFixed(3)} />
        <MetricCard label={t('metrics.validSqlRate')} value={Math.max(...chartData.map((d) => d.valid_sql), 0).toFixed(3)} />
	        <MetricCard label={t('metrics.latency')} value={`${Math.round(latencyValues.length ? Math.min(...latencyValues) : 0)} ms`} />
        <MetricCard label="Bad cases" value={chartData.reduce((sum, item) => sum + item.bad_cases, 0)} />
      </section>
      <section className="grid gap-4 xl:grid-cols-2">
        <CompareHeatmap analysis={compareAnalysis.data} />
        <CompareScatter analysis={compareAnalysis.data} />
      </section>
      <section className="grid gap-4 xl:grid-cols-3">
        <SimpleBarChart title={t('impact.promptRanking')} data={impact.data?.prompt_template_ranking as Array<Record<string, string | number>>} valueKey="execution_accuracy" />
        <SimpleBarChart title={t('impact.retrievalRanking')} data={impact.data?.retrieval_strategy_ranking as Array<Record<string, string | number>>} valueKey="execution_accuracy" />
        <SimpleBarChart title={t('impact.adapterRanking')} data={impact.data?.adapter_ranking as Array<Record<string, string | number>>} valueKey="execution_accuracy" />
      </section>
      <section className="grid gap-4 xl:grid-cols-2">
        <SimpleBarChart title={t('impact.waterfall')} data={impact.data?.accuracy_waterfall as Array<Record<string, string | number>>} valueKey="value" />
        <EChart option={{ xAxis: { type: 'value', name: t('metrics.latency') }, yAxis: { type: 'value', min: 0, max: 1, name: t('metrics.executionAccuracy') }, series: [{ type: 'scatter', symbolSize: 14, data: (impact.data?.pareto || []).map((item) => [Number(item.latency || 0), Number(item.accuracy || 0), item.run_id]) }] }} />
      </section>
      <section className="app-panel">
        <div className="mb-3 grid gap-2 md:grid-cols-3">
          {runs.data?.map((run) => (
            <label key={run.run_id} className="flex items-center gap-2 rounded border border-slate-800 bg-slate-950/50 p-2 text-sm">
              <input type="checkbox" checked={selectedIds.includes(run.run_id)} onChange={(event) => setSelected((current) => event.target.checked ? [...new Set([...current, run.run_id])] : current.filter((id) => id !== run.run_id))} />
              <span className="font-mono text-xs">{run.run_id}</span>
              <span className="text-slate-400">{run.schema_retrieval_strategy}</span>
            </label>
          ))}
        </div>
        <EChart
          option={{
            legend: {},
            xAxis: { type: 'category', data: chartData.map((item) => item.run_id) },
            yAxis: { type: 'value', min: 0, max: 1 },
            series: [
              { name: t('metrics.executionAccuracy'), type: 'bar', data: chartData.map((item) => item.accuracy), barMaxWidth: 28 },
              { name: t('metrics.validSqlRate'), type: 'bar', data: chartData.map((item) => item.valid_sql), barMaxWidth: 28 }
            ]
          }}
          height={260}
        />
      </section>
      <section className="app-panel overflow-auto">
        <table className="app-table min-w-[880px]">
          <thead><tr><th className="p-2">Run</th><th>Template</th><th>Retrieval</th><th>Adapter</th><th>Accuracy</th><th>Valid SQL</th><th>Latency</th><th>Bad cases</th><th>Rank</th></tr></thead>
          <tbody>{compare.data?.map((item) => <tr key={item.run_id} className="border-t"><td className="p-2 font-mono text-xs">{item.run_id}</td><td>{item.run?.template_id}</td><td>{item.run?.schema_retrieval_strategy}</td><td>{item.run?.generation_adapter}</td><td>{(item.metric_map.execution_accuracy || 0).toFixed(3)}</td><td>{(item.metric_map.valid_sql_rate || 0).toFixed(3)}</td><td>{(item.metric_map.latency || 0).toFixed(1)}</td><td>{item.bad_case_count}</td><td><StatusBadge status={item.rank_label} /></td></tr>)}</tbody>
        </table>
      </section>
    </div>
  );
}
