import { Copy } from 'lucide-react';
import { useTranslation } from 'react-i18next';

export function PromptPreview({ prompt }: { prompt: string }) {
  const { t } = useTranslation();
  return (
    <div className="grid gap-2">
      <button className="focus-ring inline-flex w-fit items-center gap-2 rounded bg-emerald-700 px-3 py-2 text-sm text-white" onClick={() => void navigator.clipboard.writeText(prompt)}>
        <Copy className="h-4 w-4" /> {t('common.copy')}
      </button>
      <pre className="min-h-64 overflow-auto rounded bg-slate-950 p-4 text-sm text-slate-50">{prompt}</pre>
    </div>
  );
}
