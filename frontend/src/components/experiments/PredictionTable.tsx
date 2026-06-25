import { Download } from 'lucide-react';
import { useMemo, useState } from 'react';
import { useTranslation } from 'react-i18next';
import type { Prediction } from '../../api/types';
import { StatusBadge } from '../common/StatusBadge';

export function PredictionTable({ predictions, onSelect, filterSource = '' }: { predictions: Prediction[]; onSelect: (prediction: Prediction) => void; filterSource?: string }) {
  const { t } = useTranslation();
  const [validation, setValidation] = useState('');
  const [execution, setExecution] = useState('');
  const filtered = useMemo(
    () => predictions.filter((item) => (!validation || item.validation_status === validation) && (!execution || item.execution_status === execution)),
    [execution, predictions, validation]
  );

  const exportCsv = () => {
    const header = ['question_id', 'validation_status', 'execution_status', 'latency_ms', 'error_type'];
    const rows = filtered.map((item) => header.map((key) => JSON.stringify(String(item[key as keyof Prediction] ?? ''))).join(','));
    const blob = new Blob([[header.join(','), ...rows].join('\n')], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = 'predictions.csv';
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <section className="app-panel">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-3">
        <h3 className="font-semibold">{t('results.predictions')}</h3>
        <div className="flex flex-wrap gap-2">
          <select className="app-input py-1 text-sm" value={validation} onChange={(event) => setValidation(event.target.value)}>
            <option value="">{t('results.all')}</option>
            <option value="valid">valid</option>
            <option value="blocked">blocked</option>
            <option value="generation_error">generation_error</option>
          </select>
          <select className="app-input py-1 text-sm" value={execution} onChange={(event) => setExecution(event.target.value)}>
            <option value="">{t('results.all')}</option>
            <option value="success">success</option>
            <option value="skipped">skipped</option>
            <option value="error">error</option>
          </select>
          <button className="app-button-secondary inline-flex items-center gap-2 px-2 py-1" onClick={exportCsv}>
            <Download className="h-4 w-4" /> {t('common.exportCsv')}
          </button>
        </div>
      </div>
      <div className="overflow-auto">
        <table className="app-table min-w-[860px]">
          <thead>
            <tr>
              <th className="p-2">ID</th>
              <th className="p-2">{t('benchmarks.questions')}</th>
              <th className="p-2">{t('results.validation')}</th>
              <th className="p-2">{t('results.execution')}</th>
              <th className="p-2">{t('metrics.latency')}</th>
              {filterSource && <th className="p-2">{t('drilldown.filterSource')}</th>}
              <th className="p-2">{t('results.detail')}</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((item) => (
              <tr key={item.prediction_id}>
                <td className="p-2 font-mono text-xs">{item.question_id}</td>
                <td className="max-w-md truncate p-2">{item.question}</td>
                <td className="p-2"><StatusBadge status={item.validation_status} /></td>
                <td className="p-2"><StatusBadge status={item.execution_status} /></td>
                <td className="p-2">{item.latency_ms.toFixed(1)} ms</td>
                {filterSource && <td className="p-2"><span className="rounded bg-cyan-400/10 px-2 py-1 text-xs text-cyan-100">{filterSource}</span></td>}
                <td className="p-2"><button className="text-cyan-300 underline" onClick={() => onSelect(item)}>{t('results.openDetail')}</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
