import { useMutation } from '@tanstack/react-query';
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { text2sqlApi } from '../api/text2sqlApi';
import { SqlEditor } from '../components/sql/SqlEditor';
import { SqlValidationPanel } from '../components/sql/SqlValidationPanel';

export function SqlSafetyLabPage() {
  const { t } = useTranslation();
  const [sql, setSql] = useState('SELECT order_id FROM orders LIMIT 5');
  const mutation = useMutation({ mutationFn: () => text2sqlApi.debugSql(sql) });
  const examples = ['SELECT order_id FROM orders LIMIT 5', 'SELECT * FROM orders', 'DROP TABLE orders', "SELECT missing_column FROM orders LIMIT 5"];
  return (
    <div className="grid gap-4">
      <h2 className="text-2xl font-semibold">{t('navigation.sqlSafetyLab')}</h2>
      <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_380px]">
        <section className="app-panel grid gap-3">
          <h3 className="font-semibold">{t('safety.ruleDebugger')}</h3>
          <SqlEditor value={sql} onChange={setSql} />
          <button className="app-button-primary w-fit" onClick={() => mutation.mutate()}>{t('common.validate')}</button>
          <SqlValidationPanel result={mutation.data} />
        </section>
        <aside className="grid content-start gap-4">
          <section className="app-card">
            <h3 className="mb-3 font-semibold">{t('sql.unsafeQuery')}</h3>
            <div className="grid gap-2">{examples.map((example) => <button key={example} className="rounded border border-slate-800 bg-slate-950/60 p-2 text-left font-mono text-xs" onClick={() => setSql(example)}>{example}</button>)}</div>
          </section>
          <section className="app-card">
            <h3 className="font-semibold">{t('safety.ruleMatrix')}</h3>
            <pre className="code-panel mt-3 max-h-96">{JSON.stringify(mutation.data || {}, null, 2)}</pre>
          </section>
        </aside>
      </div>
    </div>
  );
}
