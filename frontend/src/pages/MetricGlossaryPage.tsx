import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { text2sqlApi } from '../api/text2sqlApi';

export function MetricGlossaryPage() {
  const { t } = useTranslation();
  const definitions = useQuery({ queryKey: ['metric-definitions'], queryFn: text2sqlApi.metricDefinitions });
  return <div className="grid gap-4"><h2 className="text-2xl font-semibold">{t('navigation.metricGlossary')}</h2>{Object.entries(definitions.data || {}).map(([key, value]) => <div key={key} className="app-card"><h3 className="font-semibold">{key}</h3><p className="text-slate-300">{value}</p></div>)}</div>;
}
