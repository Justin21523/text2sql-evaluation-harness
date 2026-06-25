import { X } from 'lucide-react';
import { useTranslation } from 'react-i18next';

export interface ActiveFilter {
  key: string;
  label: string;
  value: string;
}

export function ActiveFilterBar({ filters, onRemove, onClear }: { filters: ActiveFilter[]; onRemove: (key: string) => void; onClear: () => void }) {
  const { t } = useTranslation();
  if (!filters.length) return null;
  return (
    <section className="app-panel flex flex-wrap items-center gap-2">
      <span className="text-sm text-slate-400">{t('drilldown.activeFilters')}</span>
      {filters.map((filter) => (
        <button key={filter.key} className="inline-flex items-center gap-1 rounded border border-cyan-300/20 bg-cyan-400/10 px-2 py-1 text-xs text-cyan-50" onClick={() => onRemove(filter.key)}>
          {filter.label}: {filter.value}
          <X className="h-3 w-3" />
        </button>
      ))}
      <button className="app-button-secondary ml-auto text-xs" onClick={onClear}>{t('drilldown.clearFilters')}</button>
    </section>
  );
}
