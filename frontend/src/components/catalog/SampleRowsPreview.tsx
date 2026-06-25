import { useTranslation } from 'react-i18next';
import type { ColumnInfo } from '../../api/types';

export function SampleRowsPreview({ columns = [] }: { columns?: ColumnInfo[] }) {
  const { t } = useTranslation();
  return (
    <div>
      <h3 className="mb-2 text-sm font-semibold">{t('schema.sampleRows')}</h3>
      <pre className="overflow-auto rounded bg-slate-950 p-3 text-xs text-slate-50">{JSON.stringify(columns.map((c) => ({ [c.column_name]: c.sample_values })), null, 2)}</pre>
    </div>
  );
}
