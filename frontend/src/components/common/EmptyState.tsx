import { useTranslation } from 'react-i18next';

export function EmptyState() {
  const { t } = useTranslation();
  return <div className="rounded border border-dashed border-slate-700 bg-slate-950/60 p-6 text-center text-slate-400">{t('common.empty')}</div>;
}
