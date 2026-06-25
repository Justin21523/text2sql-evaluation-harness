import { useTranslation } from 'react-i18next';
import { useEvaluationRuns } from '../../hooks/useEvaluationRuns';
import { EmptyState } from '../common/EmptyState';
import { RunTable } from './RunTable';

export function AblationComparison() {
  const { t } = useTranslation();
  const runs = useEvaluationRuns();
  if (!runs.data?.length) return <EmptyState />;
  return <section className="grid gap-3"><h2 className="text-xl font-semibold">{t('navigation.ablationDashboard')}</h2><RunTable runs={runs.data} /></section>;
}
