import { useTranslation } from 'react-i18next';

export function SqlDiffViewer({ generated, gold }: { generated: string; gold: string }) {
  const { t } = useTranslation();
  return (
    <div className="grid gap-3 md:grid-cols-2">
      <pre className="overflow-auto rounded bg-slate-950 p-3 text-xs text-slate-50"><strong>{t('sql.generatedSql')}</strong>{"\n"}{generated}</pre>
      <pre className="overflow-auto rounded bg-slate-900 p-3 text-xs text-slate-50"><strong>{t('sql.goldSql')}</strong>{"\n"}{gold}</pre>
    </div>
  );
}
