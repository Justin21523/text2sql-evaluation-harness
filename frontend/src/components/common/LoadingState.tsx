import { useTranslation } from 'react-i18next';

export function LoadingState() {
  const { t } = useTranslation();
  return <div className="animate-pulse rounded border border-slate-800 bg-slate-950/70 p-4 text-slate-400">{t('common.loading')}</div>;
}

export function SkeletonPanel({ rows = 3 }: { rows?: number }) {
  return (
    <div className="app-panel animate-pulse">
      <div className="mb-4 h-4 w-40 rounded bg-slate-800" />
      <div className="grid gap-2">
        {Array.from({ length: rows }).map((_, index) => <div key={index} className="h-3 rounded bg-slate-800/80" />)}
      </div>
    </div>
  );
}
