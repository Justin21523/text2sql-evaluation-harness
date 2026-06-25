import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { text2sqlApi } from '../../api/text2sqlApi';
import { useSchemaCatalog } from '../../hooks/useSchemaCatalog';
import { EmptyState } from '../common/EmptyState';
import { ErrorState } from '../common/ErrorState';
import { LoadingState } from '../common/LoadingState';
import { ColumnTable } from './ColumnTable';
import { SampleRowsPreview } from './SampleRowsPreview';
import { TableCard } from './TableCard';

export function SchemaExplorer() {
  const [selected, setSelected] = useState('orders');
  const tables = useSchemaCatalog();
  const table = useQuery({ queryKey: ['table', selected], queryFn: () => text2sqlApi.table(selected), enabled: Boolean(selected) });
  if (tables.isLoading) return <LoadingState />;
  if (tables.isError) return <ErrorState />;
  if (!tables.data?.length) return <EmptyState />;
  return (
    <div className="grid gap-4 lg:grid-cols-[320px_1fr]">
      <div className="grid gap-3">
        {tables.data.map((item) => <TableCard key={item.table_name} table={item} onSelect={setSelected} />)}
      </div>
      <section className="app-panel">
        {table.data && (
          <div className="grid gap-4">
            <div>
              <h2 className="text-xl font-semibold">{table.data.table_name}</h2>
              <p className="text-slate-400">{table.data.description}</p>
            </div>
            <ColumnTable columns={table.data.columns} />
            <SampleRowsPreview columns={table.data.columns} />
          </div>
        )}
      </section>
    </div>
  );
}
