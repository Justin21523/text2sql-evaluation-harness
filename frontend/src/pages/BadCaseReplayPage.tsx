import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import type { BadCase } from '../api/types';
import { text2sqlApi } from '../api/text2sqlApi';
import { BadCaseReplayPanel } from '../components/badcases/BadCaseReplayPanel';
import { BadCaseTable } from '../components/badcases/BadCaseTable';
import { EChart } from '../components/charts/EChart';
import { ActiveFilterBar } from '../components/common/ActiveFilterBar';
import { EmptyState } from '../components/common/EmptyState';
import { useBadCases } from '../hooks/useBadCases';

export function BadCaseReplayPage() {
  const { t } = useTranslation();
  const [params, setParams] = useSearchParams();
  const [runId, setRunId] = useState(params.get('run_id') || localStorage.getItem('text2sql.selectedRunId') || '');
  const [caseType, setCaseType] = useState('');
  const [replayStatus, setReplayStatus] = useState('');
  const cases = useBadCases({ run_id: runId || undefined, case_type: caseType || undefined, replay_status: replayStatus || undefined, difficulty: params.get('difficulty') || undefined, tag: params.get('tag') || undefined, table: params.get('table') || undefined, semantic_error_type: params.get('semantic_error_type') || undefined });
  const analytics = useQuery({ queryKey: ['bad-case-analytics'], queryFn: text2sqlApi.badCaseAnalytics });
  const [selected, setSelected] = useState<BadCase | undefined>();
  const byType = Object.entries((analytics.data?.by_error_type || {}) as Record<string, number>).map(([name, value]) => ({ name, value }));
  const byReview = Object.entries((analytics.data?.by_review_status || {}) as Record<string, number>).map(([name, value]) => ({ name, value }));
  const activeFilters = ['difficulty', 'tag', 'table', 'semantic_error_type']
    .map((key) => ({ key, label: key, value: params.get(key) || '' }))
    .filter((item) => item.value);
  const clearFilters = () => {
    const next = new URLSearchParams();
    if (runId) next.set('run_id', runId);
    setParams(next);
  };
  const removeFilter = (key: string) => {
    const next = new URLSearchParams(params);
    next.delete(key);
    next.delete('chart_source');
    setParams(next);
  };
  const source = params.get('chart_source');
  return (
    <div className="grid gap-4">
      <h2 className="text-2xl font-semibold">{t('navigation.badCaseReplay')}</h2>
      {source && <section className="app-panel border-cyan-300/20 bg-cyan-400/5 text-sm text-cyan-100">{t('drilldown.fromChart')}: {source}</section>}
      <ActiveFilterBar filters={activeFilters} onRemove={removeFilter} onClear={clearFilters} />
      <section className="grid gap-4 md:grid-cols-3">
        <div className="app-card"><div className="text-sm text-slate-400">{t('badCases.analytics')}</div><div className="text-2xl font-semibold text-cyan-50">{analytics.data?.total || 0}</div></div>
        <div className="chart-panel"><div className="mb-2 text-sm text-slate-400">{t('analytics.errorTreemap')}</div><EChart height={180} option={{ series: [{ type: 'treemap', breadcrumb: { show: false }, data: byType }] }} /></div>
        <div className="chart-panel"><div className="mb-2 text-sm text-slate-400">{t('analytics.reviewDonut')}</div><EChart height={180} option={{ series: [{ type: 'pie', radius: ['45%', '70%'], data: byReview }] }} /></div>
      </section>
      <section className="app-panel grid gap-3 md:grid-cols-3">
        <label className="grid gap-1 text-sm">run_id
          <input className="app-input" value={runId} onChange={(event) => { setRunId(event.target.value); localStorage.setItem('text2sql.selectedRunId', event.target.value); }} />
        </label>
        <label className="grid gap-1 text-sm">{t('badCases.caseType')}
          <select className="app-input" value={caseType} onChange={(event) => setCaseType(event.target.value)}>
            <option value="">{t('results.all')}</option>
            <option value="syntax_error">syntax_error</option>
            <option value="schema_linking_error">schema_linking_error</option>
            <option value="unsafe_sql">unsafe_sql</option>
            <option value="unknown_error">unknown_error</option>
          </select>
        </label>
        <label className="grid gap-1 text-sm">{t('badCases.replayStatus')}
          <select className="app-input" value={replayStatus} onChange={(event) => setReplayStatus(event.target.value)}>
            <option value="">{t('results.all')}</option>
            <option value="pending">pending</option>
            <option value="passed">passed</option>
            <option value="failed">failed</option>
          </select>
        </label>
      </section>
      <div className="flex justify-end"><a className="app-button-secondary text-sm" href={text2sqlApi.reviewedBadCasesCsvUrl()}>{t('badCases.exportReviewed')}</a></div>
      {cases.data?.length ? <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_560px]"><BadCaseTable cases={cases.data} onSelect={setSelected} /><BadCaseReplayPanel item={selected || cases.data[0]} /></div> : <EmptyState />}
    </div>
  );
}
