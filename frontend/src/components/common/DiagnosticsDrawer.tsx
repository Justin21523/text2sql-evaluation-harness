import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { ConfigViewer } from './ConfigViewer';

export function DiagnosticsDrawer({ title, value }: { title?: string; value: unknown }) {
  const { t } = useTranslation();
  const [open, setOpen] = useState(false);
  return (
    <section className="app-panel">
      <button className="flex w-full items-center justify-between text-left" onClick={() => setOpen((current) => !current)}>
        <span className="font-semibold">{title || t('diagnostics.title')}</span>
        <span className="text-sm text-cyan-300">{open ? t('diagnostics.hide') : t('diagnostics.show')}</span>
      </button>
      {open && <div className="mt-3"><ConfigViewer value={value} /></div>}
    </section>
  );
}
