import { useTranslation } from 'react-i18next';
import type { ColumnInfo } from '../../api/types';

export function ColumnTable({ columns = [] }: { columns?: ColumnInfo[] }) {
  const { t } = useTranslation();
  return (
    <table className="w-full text-left text-sm">
      <thead className="text-slate-400">
        <tr>
          <th className="py-2">{t('schema.columns')}</th>
          <th>{t('schema.dataType')}</th>
          <th>{t('schema.description')}</th>
        </tr>
      </thead>
      <tbody>
        {columns.map((column) => (
          <tr key={column.column_name} className="border-t border-slate-100">
            <td className="py-2 font-medium">{column.column_name}</td>
            <td>{column.data_type}</td>
            <td>{column.description}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
