import { useTranslation } from 'react-i18next';
import type { PromptTemplate } from '../../api/types';

export function PromptTemplateSelector({ templates, value, onChange }: { templates: PromptTemplate[]; value: string; onChange: (id: string) => void }) {
  const { t } = useTranslation();
  return (
    <label className="grid gap-1 text-sm">
      {t('prompts.template')}
      <select className="app-input" value={value} onChange={(event) => onChange(event.target.value)}>
        {templates.map((template) => <option key={template.template_id} value={template.template_id}>{template.name}</option>)}
      </select>
    </label>
  );
}
