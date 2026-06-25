import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { text2sqlApi } from '../api/text2sqlApi';
import { ConfigViewer } from '../components/common/ConfigViewer';
import { MetricCard } from '../components/common/MetricCard';

export function RegressionSuitePage() {
  const { t } = useTranslation();
  const queryClient = useQueryClient();
  const suites = useQuery({ queryKey: ['regression-suites'], queryFn: text2sqlApi.regressionSuites });
  const runs = useQuery({ queryKey: ['runs'], queryFn: text2sqlApi.runs });
  const [name, setName] = useState('Bad case regression suite');
  const [selectedSuite, setSelectedSuite] = useState('');
  const [before, setBefore] = useState('');
  const [after, setAfter] = useState('');
  const create = useMutation({
    mutationFn: () => text2sqlApi.createRegressionSuite({ name, benchmark_id: 'sample', filters: { replay_status: 'failed' } }),
    onSuccess: (suite) => {
      setSelectedSuite(suite.suite_id);
      void queryClient.invalidateQueries({ queryKey: ['regression-suites'] });
    }
  });
  const runSuite = useMutation({
    mutationFn: () => text2sqlApi.runRegressionSuite(selectedSuite, { template_id: 'schema_only', schema_retrieval_strategy: 'keyword', generation_adapter: 'mock' })
  });
  const compare = useMutation({
    mutationFn: () => text2sqlApi.compareRegressionSuite(selectedSuite, before, after)
  });
  const suite = suites.data?.find((item) => item.suite_id === selectedSuite) || suites.data?.[0];

  return (
    <div className="grid gap-4">
      <h2 className="text-2xl font-semibold">{t('navigation.regressionSuites')}</h2>
      <section className="grid gap-4 md:grid-cols-4">
        <MetricCard label={t('regression.suites')} value={suites.data?.length || 0} />
        <MetricCard label={t('regression.cases')} value={suite?.case_count || 0} />
        <MetricCard label={t('regression.fixed')} value={compare.data?.fixed.length || 0} />
        <MetricCard label={t('regression.newlyBroken')} value={compare.data?.newly_broken.length || 0} />
      </section>
      <section className="app-panel grid gap-4 lg:grid-cols-3">
        <label className="grid gap-1 text-sm">{t('regression.createSuite')}
          <input className="app-input" value={name} onChange={(event) => setName(event.target.value)} />
          <button className="app-button-primary mt-2 w-fit" onClick={() => create.mutate()}>{t('regression.createFromFailed')}</button>
        </label>
        <label className="grid gap-1 text-sm">{t('regression.selectedSuite')}
          <select className="app-input" value={selectedSuite || suite?.suite_id || ''} onChange={(event) => setSelectedSuite(event.target.value)}>
            {suites.data?.map((item) => <option key={item.suite_id} value={item.suite_id}>{item.name} ({item.case_count})</option>)}
          </select>
          <button className="app-button-secondary mt-2 w-fit" disabled={!suite} onClick={() => runSuite.mutate()}>{t('regression.rerun')}</button>
        </label>
        <div className="grid gap-2 text-sm">
          <span>{t('regression.compare')}</span>
          <select className="app-input" value={before} onChange={(event) => setBefore(event.target.value)}><option value="">before</option>{runs.data?.map((run) => <option key={run.run_id} value={run.run_id}>{run.run_id}</option>)}</select>
          <select className="app-input" value={after} onChange={(event) => setAfter(event.target.value)}><option value="">after</option>{runs.data?.map((run) => <option key={run.run_id} value={run.run_id}>{run.run_id}</option>)}</select>
          <button className="app-button-primary w-fit" disabled={!selectedSuite || !before || !after} onClick={() => compare.mutate()}>{t('common.compare')}</button>
        </div>
      </section>
      <section className="grid gap-4 lg:grid-cols-2">
        <div className="app-panel"><h3 className="mb-3 font-semibold">{t('regression.suites')}</h3><ConfigViewer value={suites.data || []} /></div>
        <div className="app-panel"><h3 className="mb-3 font-semibold">{t('regression.compareResult')}</h3><ConfigViewer value={compare.data || runSuite.data || {}} /></div>
      </section>
    </div>
  );
}
