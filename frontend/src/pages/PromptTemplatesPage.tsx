import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { text2sqlApi } from '../api/text2sqlApi';
import { PromptPreview } from '../components/prompts/PromptPreview';
import { PromptTemplateSelector } from '../components/prompts/PromptTemplateSelector';
import { usePromptTemplates } from '../hooks/usePromptTemplates';

export function PromptTemplatesPage() {
  const { t } = useTranslation();
  const queryClient = useQueryClient();
  const templates = usePromptTemplates();
  const [templateId, setTemplateId] = useState('schema_only');
  const selected = templates.data?.find((template) => template.template_id === templateId);
  const [draft, setDraft] = useState({ template_id: 'schema_only', name: '', description: '', template_text: '', config: {} as Record<string, unknown> });
  useEffect(() => {
    if (selected) setDraft({ template_id: selected.template_id, name: selected.name, description: selected.description, template_text: selected.template_text, config: selected.config || {} });
  }, [selected]);
  const save = useMutation({ mutationFn: text2sqlApi.upsertTemplate, onSuccess: () => void queryClient.invalidateQueries({ queryKey: ['prompt-templates'] }) });
  const duplicate = useMutation({ mutationFn: () => text2sqlApi.duplicateTemplate(templateId), onSuccess: () => void queryClient.invalidateQueries({ queryKey: ['prompt-templates'] }) });
  const versions = useQuery({ queryKey: ['template-versions', templateId], queryFn: () => text2sqlApi.templateVersions(templateId), enabled: Boolean(templateId) });
  const lint = useQuery({ queryKey: ['template-lint', templateId], queryFn: () => text2sqlApi.lintTemplate(templateId), enabled: Boolean(templateId) });
  const prompt = useQuery({ queryKey: ['rendered-prompt', templateId], queryFn: () => text2sqlApi.renderPrompt({ template_id: templateId, question: 'What were the top 5 products by revenue last month?', database_id: 'retail_sample' }) });
  return (
    <div className="grid gap-4">
      <h2 className="text-2xl font-semibold">{t('navigation.promptTemplates')}</h2>
      <div className="grid gap-4 lg:grid-cols-[360px_1fr]">
        <section className="app-panel">
          {templates.data && <PromptTemplateSelector templates={templates.data} value={templateId} onChange={setTemplateId} />}
          <div className="mt-4 grid gap-3">
            {templates.data?.map((template) => <button key={template.template_id} className={`rounded border p-3 text-left ${template.template_id === templateId ? 'border-cyan-300 bg-cyan-400/10' : 'border-slate-800 bg-slate-950/50'}`} onClick={() => setTemplateId(template.template_id)}><div className="font-medium">{template.name}</div><div className="text-xs text-slate-400">v{template.version || 1} · {template.template_id}</div></button>)}
          </div>
        </section>
        <section className="grid gap-4">
          <div className="app-panel">
            <h3 className="mb-3 font-semibold">{t('prompts.editor')}</h3>
            <div className="grid gap-3 md:grid-cols-2">
              <input className="app-input" value={draft.name} onChange={(event) => setDraft({ ...draft, name: event.target.value })} />
              <input className="app-input font-mono" value={draft.template_id} onChange={(event) => setDraft({ ...draft, template_id: event.target.value })} />
            </div>
            <textarea className="app-input mt-3 min-h-48 w-full font-mono text-sm" value={draft.template_text} onChange={(event) => setDraft({ ...draft, template_text: event.target.value })} />
            <div className="mt-3 flex flex-wrap gap-2">
              <button className="app-button-primary text-sm" onClick={() => save.mutate(draft)}>{t('common.applyFilters')}</button>
              <button className="app-button-secondary" onClick={() => duplicate.mutate()}>{t('common.copy')}</button>
              <a className="app-button-secondary" href={text2sqlApi.templateYamlUrl(templateId)}>{t('prompts.exportYaml')}</a>
            </div>
          </div>
          <div className="grid gap-4 md:grid-cols-2">
            <section className="app-card"><h3 className="font-semibold">{t('prompts.lint')}</h3><pre className="code-panel mt-3">{JSON.stringify(lint.data || {}, null, 2)}</pre></section>
            <section className="app-card"><h3 className="font-semibold">{t('prompts.versionHistory')}</h3><pre className="code-panel mt-3 max-h-48">{JSON.stringify(versions.data || [], null, 2)}</pre></section>
          </div>
          <PromptPreview prompt={prompt.data?.prompt || ''} />
        </section>
      </div>
    </div>
  );
}
