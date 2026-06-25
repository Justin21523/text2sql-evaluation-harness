import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { text2sqlApi } from '../../api/text2sqlApi';
import { useBenchmarks } from '../../hooks/useBenchmarks';
import { usePromptTemplates } from '../../hooks/usePromptTemplates';
import { ConfigViewer } from '../common/ConfigViewer';
import { ErrorState } from '../common/ErrorState';
import { LoadingState } from '../common/LoadingState';

export function EvaluationRunForm() {
  const { t } = useTranslation();
  const client = useQueryClient();
  const benchmarks = useBenchmarks();
  const templates = usePromptTemplates();
  const [form, setForm] = useState({ benchmark_id: 'sample', template_id: 'schema_only', schema_retrieval_strategy: 'keyword', generation_adapter: 'mock', limit: 20, self_correction: false });
  const mutation = useMutation({
    mutationFn: text2sqlApi.runEvaluation,
    onSuccess: () => void client.invalidateQueries({ queryKey: ['runs'] })
  });
  if (benchmarks.isLoading || templates.isLoading) return <LoadingState />;
  if (benchmarks.isError || templates.isError) return <ErrorState />;
  return (
    <section className="app-panel grid gap-4">
      <div className="grid gap-3 md:grid-cols-2">
        <label className="grid gap-1 text-sm">{t('benchmarks.benchmark')}
	          <select className="app-input" value={form.benchmark_id} onChange={(e) => setForm({ ...form, benchmark_id: e.target.value })}>
            {benchmarks.data?.map((b) => <option key={b.benchmark_id} value={b.benchmark_id}>{b.name}</option>)}
          </select>
        </label>
        <label className="grid gap-1 text-sm">{t('prompts.template')}
	          <select className="app-input" value={form.template_id} onChange={(e) => setForm({ ...form, template_id: e.target.value })}>
            {templates.data?.map((template) => <option key={template.template_id} value={template.template_id}>{template.name}</option>)}
          </select>
        </label>
        <label className="grid gap-1 text-sm">{t('forms.strategy')}
	          <select className="app-input" value={form.schema_retrieval_strategy} onChange={(e) => setForm({ ...form, schema_retrieval_strategy: e.target.value })}>
            <option value="keyword">keyword</option>
            <option value="table_keyword">table_keyword</option>
            <option value="column_keyword">column_keyword</option>
            <option value="mock_embedding">mock_embedding</option>
          </select>
        </label>
        <label className="grid gap-1 text-sm">{t('forms.adapter')}
	          <select className="app-input" value={form.generation_adapter} onChange={(e) => setForm({ ...form, generation_adapter: e.target.value })}>
	            <option value="mock">mock</option>
	            <option value="llama_cpp">llama_cpp</option>
	            <option value="openai_compatible">openai_compatible</option>
	            <option value="local">local</option>
	          </select>
	        </label>
	        <label className="grid gap-1 text-sm">{t('forms.sampleSize')}
	          <input className="app-input" type="number" min={1} max={500} value={form.limit} onChange={(e) => setForm({ ...form, limit: Number(e.target.value) })} />
	        </label>
	        <label className="flex items-center gap-2 rounded border border-slate-800 bg-slate-950/50 p-3 text-sm">
	          <input type="checkbox" checked={form.self_correction} onChange={(e) => setForm({ ...form, self_correction: e.target.checked })} />
	          <span>{t('runner.selfCorrection')}</span>
	        </label>
	      </div>
      <button className="app-button-primary w-fit" disabled={mutation.isPending || form.limit < 1} onClick={() => mutation.mutate(form)}>{t('common.run')}</button>
      <ConfigViewer value={form} />
      {mutation.isError && <ErrorState message={t('errors.evaluationFailed')} />}
    </section>
  );
}
