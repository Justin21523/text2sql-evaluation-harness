import type { TableInfo } from '../../api/types';

export function TableCard({ table, onSelect }: { table: TableInfo; onSelect: (name: string) => void }) {
  return (
    <button className="w-full rounded-lg border border-slate-800 bg-slate-950/70 p-3 text-left hover:border-cyan-300" onClick={() => onSelect(table.table_name)}>
      <div className="font-semibold">{table.table_name}</div>
      <div className="text-sm text-slate-400">{table.description}</div>
      <div className="mt-2 text-xs text-slate-400">{table.row_count} rows</div>
    </button>
  );
}
