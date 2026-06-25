import { useTranslation } from 'react-i18next';

export function LoadingState() {
  const { t } = useTranslation();
  return <div className="animate-pulse rounded border border-slate-800 bg-slate-950/70 p-4 text-slate-400">{t('common.loading')}</div>;
}
