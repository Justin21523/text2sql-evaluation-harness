import { useMutation, useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { text2sqlApi } from '../api/text2sqlApi';
import { ConfigViewer } from '../components/common/ConfigViewer';
import { useEvaluationRuns } from '../hooks/useEvaluationRuns';

export function ReportBuilderPage() {
  const { t } = useTranslation();
  const runs = useEvaluationRuns();
  const [selected, setSelected] = useState<string[]>([]);
  const [format, setFormat] = useState<'html' | 'markdown' | 'zip'>('html');
  const [sections, setSections] = useState(['executive_summary', 'impact', 'llm_appendix', 'bad_cases', 'config']);
  const [charts, setCharts] = useState(['trend', 'taxonomy', 'impact']);
  const history = useQuery({ queryKey: ['report-history'], queryFn: text2sqlApi.reportHistory });
  const report = useMutation({
    mutationFn: () => text2sqlApi.buildReport({ run_ids: selected.length ? selected : (runs.data || []).slice(0, 2).map((run) => run.run_id), chart_ids: charts, include_sections: sections, format }),
    onSuccess: (data) => {
      if (format === 'zip') {
        const url = URL.createObjectURL(data as Blob);
        window.open(url, '_blank');
      }
      void history.refetch();
    }
  });
  const toggleSection = (section: string) => setSections((items) => items.includes(section) ? items.filter((item) => item !== section) : [...items, section]);
  const toggleChart = (chart: string) => setCharts((items) => items.includes(chart) ? items.filter((item) => item !== chart) : [...items, chart]);
  const selectedRuns = selected.length ? (runs.data || []).filter((run) => selected.includes(run.run_id)) : (runs.data || []).slice(0, 2);
  return (
    <div className="grid gap-4">
      <h2 className="text-2xl font-semibold">{t('navigation.reportBuilder')}</h2>
      <section className="app-panel grid gap-4 xl:grid-cols-4">
        <div>
          <h3 className="mb-2 font-semibold">{t('reports.builder.runs')}</h3>
          <div className="grid max-h-72 gap-2 overflow-auto">
            {runs.data?.map((run) => <label key={run.run_id} className="flex items-center gap-2 text-sm"><input type="checkbox" checked={selected.includes(run.run_id)} onChange={(event) => setSelected((items) => event.target.checked ? [...items, run.run_id] : items.filter((id) => id !== run.run_id))} />{run.run_id}</label>)}
          </div>
        </div>
        <div>
          <h3 className="mb-2 font-semibold">{t('reports.builder.sections')}</h3>
          <div className="grid gap-2">{['executive_summary', 'impact', 'llm_appendix', 'bad_cases', 'config'].map((section) => <label key={section} className="rounded border border-slate-800 bg-slate-950/60 p-2 text-sm"><input className="mr-2" type="checkbox" checked={sections.includes(section)} onChange={() => toggleSection(section)} />{section}<p className="mt-1 text-xs text-slate-500">{t(`reports.sections.${section}`)}</p></label>)}</div>
        </div>
        <div>
          <h3 className="mb-2 font-semibold">{t('reports.builder.charts')}</h3>
          <div className="grid gap-2">{['trend', 'taxonomy', 'impact', 'coverage', 'observability'].map((chart) => <label key={chart} className="rounded border border-cyan-300/15 bg-cyan-400/5 p-2 text-sm"><input className="mr-2" type="checkbox" checked={charts.includes(chart)} onChange={() => toggleChart(chart)} />{chart}</label>)}</div>
        </div>
        <div className="grid content-start gap-3">
          <label className="grid gap-1 text-sm">{t('reports.builder.format')}<select className="app-input" value={format} onChange={(event) => setFormat(event.target.value as 'html' | 'markdown' | 'zip')}><option value="html">HTML</option><option value="markdown">Markdown</option><option value="zip">ZIP</option></select></label>
          <button className="app-button-primary w-fit" onClick={() => report.mutate()}>{t('reports.builder.build')}</button>
        </div>
      </section>
      <section className="grid gap-4 lg:grid-cols-2">
        <div className="app-panel">
          <h3 className="mb-3 font-semibold">{t('reports.builder.runSummary')}</h3>
          <table className="app-table">
            <tbody>{selectedRuns.map((run) => <tr key={run.run_id}><td className="p-2 font-mono text-xs">{run.run_id}</td><td>{run.template_id}</td><td>{run.schema_retrieval_strategy}</td><td>{run.generation_adapter}</td></tr>)}</tbody>
          </table>
        </div>
        <div className="app-panel">
          <h3 className="mb-3 font-semibold">{t('reports.builder.executiveSummary')}</h3>
          <p className="text-sm text-slate-300">{t('reports.builder.executiveSummaryText', { runs: selectedRuns.length, sections: sections.length, charts: charts.length })}</p>
          <div className="mt-3 flex flex-wrap gap-2">{charts.map((chart) => <span key={chart} className="rounded border border-cyan-300/20 bg-cyan-400/10 px-2 py-1 text-xs">{chart}</span>)}</div>
        </div>
      </section>
      {typeof report.data === 'string' && <section className="app-panel"><h3 className="mb-3 font-semibold">{t('reports.builder.preview')}</h3><iframe className="h-[520px] w-full rounded border border-slate-800 bg-white" srcDoc={report.data} /></section>}
      <section className="app-panel">
        <h3 className="mb-3 font-semibold">{t('reports.builder.history')}</h3>
        <div className="grid gap-2">{history.data?.slice(0, 6).map((item) => <a key={item.report_id} className="rounded border border-slate-800 p-3 text-sm hover:border-cyan-300/40" href={text2sqlApi.reportHistoryDownloadUrl(item.report_id)}><span className="font-mono">{item.report_id}</span> · {item.format} · {item.run_ids.join(', ')}</a>)}</div>
      </section>
      {report.isError && <ConfigViewer value={report.error} />}
    </div>
  );
}
