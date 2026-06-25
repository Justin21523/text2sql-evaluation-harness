import { useQuery } from '@tanstack/react-query';
import { useMemo } from 'react';
import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate, useSearchParams } from 'react-router-dom';
import type { Prediction } from '../api/types';
import { text2sqlApi } from '../api/text2sqlApi';
import { AccuracyByGroup, ErrorTreemap, LatencyHistogram, PredictionScatter, RunRadar } from '../components/charts/AnalysisCharts';
import { ActiveFilterBar } from '../components/common/ActiveFilterBar';
import { EmptyState } from '../components/common/EmptyState';
import { MetricCard } from '../components/common/MetricCard';
import { PredictionDetailDrawer } from '../components/experiments/PredictionDetailDrawer';
import { PredictionTable } from '../components/experiments/PredictionTable';
import { useEvaluationRuns } from '../hooks/useEvaluationRuns';

export function EvaluationResultsPage() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const runs = useEvaluationRuns();
  const [runId, setRunId] = useState(params.get('run_id') || '');
  const [selectedPrediction, setSelectedPrediction] = useState<Prediction | undefined>();
  const selected = runId || params.get('run_id') || localStorage.getItem('text2sql.selectedRunId') || runs.data?.[0]?.run_id || '';
  const metrics = useQuery({ queryKey: ['metrics', selected], queryFn: () => text2sqlApi.metrics(selected), enabled: Boolean(selected) });
  const analysis = useQuery({ queryKey: ['run-analysis', selected], queryFn: () => text2sqlApi.runAnalysis(selected), enabled: Boolean(selected) });
  const predictions = useQuery({ queryKey: ['predictions', selected], queryFn: () => text2sqlApi.predictions(selected), enabled: Boolean(selected) });
  const setFilter = (key: string, value: string) => {
    const next = new URLSearchParams(params);
    if (value) next.set(key, value); else next.delete(key);
    if (key !== 'run_id') next.set('run_id', selected);
    if (key !== 'chart_source' && value) next.set('chart_source', key);
    setParams(next);
  };
  useEffect(() => {
    if (selected) localStorage.setItem('text2sql.selectedRunId', selected);
  }, [selected]);
  const activeFilters = ['error_type', 'difficulty', 'tag', 'table', 'semantic_error_type']
    .map((key) => ({ key, label: key, value: params.get(key) || '' }))
    .filter((item) => item.value);
  const clearFilters = () => {
    const next = new URLSearchParams();
    if (selected) next.set('run_id', selected);
    setParams(next);
  };
  const removeFilter = (key: string) => {
    const next = new URLSearchParams(params);
    next.delete(key);
    next.delete('chart_source');
    setParams(next);
  };
  const filterSource = params.get('chart_source') || activeFilters.map((item) => item.key).join(', ');
  const filteredPredictions = useMemo(() => {
    const errorType = params.get('error_type');
    const difficulty = params.get('difficulty');
    const tag = params.get('tag');
    const table = params.get('table');
    return (predictions.data || []).filter((item) =>
      (!errorType || (item.error_type || 'correct') === errorType) &&
      (!difficulty || item.difficulty === difficulty) &&
      (!tag || item.tags.includes(tag)) &&
      (!table || item.retrieved_tables.includes(table))
    );
  }, [params, predictions.data]);
  if (!runs.data?.length) return <EmptyState />;
  return (
    <div className="grid gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-2xl font-semibold">{t('navigation.evaluationResults')}</h2>
        <div className="flex flex-wrap gap-2">
          <select className="app-input w-fit" value={selected} onChange={(e) => { setRunId(e.target.value); localStorage.setItem('text2sql.selectedRunId', e.target.value); setFilter('run_id', e.target.value); }}>
            {runs.data?.map((run) => <option key={run.run_id} value={run.run_id}>{run.run_id}</option>)}
          </select>
          <a className="app-button-secondary" href={text2sqlApi.reportMarkdownUrl(selected)}>{t('reports.downloadMarkdown')}</a>
          <a className="app-button-secondary" href={text2sqlApi.reportJsonUrl(selected)}>{t('reports.downloadJson')}</a>
          <a className="app-button-secondary" href={text2sqlApi.predictionsCsvUrl(selected)}>{t('reports.downloadPredictionsCsv')}</a>
          <a className="app-button-primary text-sm" href={text2sqlApi.reportZipUrl(selected)}>{t('reports.downloadZip')}</a>
        </div>
      </div>
      <ActiveFilterBar filters={activeFilters} onRemove={removeFilter} onClear={clearFilters} />
      <div className="grid gap-4 md:grid-cols-3 xl:grid-cols-6">{metrics.data?.map((metric) => <MetricCard key={metric.metric_name} label={metric.metric_name} value={metric.value.toFixed(3)} />)}</div>
      <section className="grid gap-4 xl:grid-cols-2">
        <RunRadar analysis={analysis.data} />
        <LatencyHistogram analysis={analysis.data} />
        <ErrorTreemap analysis={analysis.data} onSelect={(name) => { setFilter('error_type', name); }} />
        <PredictionScatter analysis={analysis.data} onSelect={(questionId) => {
          const prediction = predictions.data?.find((item) => item.question_id === questionId);
          if (prediction) setSelectedPrediction(prediction);
        }} />
      </section>
      <section className="grid gap-4 xl:grid-cols-3">
        <AccuracyByGroup analysis={analysis.data} groupKey="difficulty" onSelect={(value) => navigate(`/bad-cases?run_id=${selected}&difficulty=${encodeURIComponent(value)}&chart_source=difficulty`)} />
        <AccuracyByGroup analysis={analysis.data} groupKey="tags" onSelect={(value) => navigate(`/bad-cases?run_id=${selected}&tag=${encodeURIComponent(value)}&chart_source=tag`)} />
        <AccuracyByGroup analysis={analysis.data} groupKey="retrieved_tables" onSelect={(value) => navigate(`/bad-cases?run_id=${selected}&table=${encodeURIComponent(value)}&chart_source=retrieved_tables`)} />
      </section>
      {predictions.data && <PredictionTable predictions={filteredPredictions} onSelect={setSelectedPrediction} filterSource={filterSource} />}
      <PredictionDetailDrawer prediction={selectedPrediction} onClose={() => setSelectedPrediction(undefined)} />
    </div>
  );
}
