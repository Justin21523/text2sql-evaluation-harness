import { X } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import type { Prediction } from '../../api/types';
import { SqlDiffViewer } from '../sql/SqlDiffViewer';

export function PredictionDetailDrawer({ prediction, onClose }: { prediction?: Prediction; onClose: () => void }) {
  const { t } = useTranslation();
  if (!prediction) return null;
  return (
    <aside className="fixed inset-y-0 right-0 z-20 w-full overflow-auto border-l border-cyan-400/20 bg-slate-950 p-4 shadow-xl md:w-[640px]">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold">{prediction.question_id}</h2>
          <p className="text-sm text-slate-400">{prediction.question}</p>
        </div>
        <button aria-label="close" className="rounded p-2 hover:bg-slate-900" onClick={onClose}><X className="h-5 w-5" /></button>
      </div>
      <div className="grid gap-4">
        <SqlDiffViewer generated={prediction.generated_sql} gold={prediction.gold_sql} />
        <section>
          <h3 className="mb-2 font-semibold">{t('results.validation')}</h3>
          <pre className="code-panel">{JSON.stringify({ status: prediction.validation_status, errors: prediction.validation_errors, error_type: prediction.error_type, execution_error: prediction.execution_error, mismatch_reason: prediction.mismatch_reason, semantic_error: prediction.semantic_error }, null, 2)}</pre>
        </section>
        <section className="grid gap-2 rounded border border-slate-800 bg-slate-900/60 p-3 text-sm">
          <h3 className="font-semibold">{t('runner.selfCorrection')}</h3>
          <div className="grid gap-1 text-slate-300">
            <div>{t('results.correctionUsed')}: {prediction.correction_used ? t('common.yes') : t('common.no')}</div>
            <div>{t('results.correctionReason')}: {prediction.correction_reason || '-'}</div>
            <div>{t('results.semanticError')}: {prediction.semantic_error?.semantic_error_type || '-'}</div>
          </div>
        </section>
        <section>
          <h3 className="mb-2 font-semibold">{t('execution.resultPreview')}</h3>
          <pre className="code-panel">{JSON.stringify({ generated_row_count: prediction.generated_row_count, gold_row_count: prediction.gold_row_count, generated: prediction.generated_result_preview, gold: prediction.gold_result_preview }, null, 2)}</pre>
        </section>
        <section>
          <h3 className="mb-2 font-semibold">{t('models.observability')}</h3>
          <pre className="code-panel">{JSON.stringify({ adapter_latency_ms: prediction.adapter_latency_ms, token_usage: prediction.token_usage, cost_estimate: prediction.cost_estimate, adapter_config: prediction.adapter_config, raw_response_preview: prediction.raw_response_preview }, null, 2)}</pre>
        </section>
        <section>
          <h3 className="mb-2 font-semibold">{t('results.retrievedSchema')}</h3>
          <pre className="code-panel">{JSON.stringify({ tables: prediction.retrieved_tables, columns: prediction.retrieved_columns }, null, 2)}</pre>
        </section>
        <section>
          <h3 className="mb-2 font-semibold">{t('results.prompt')}</h3>
          <pre className="code-panel max-h-72">{prediction.prompt_text}</pre>
        </section>
      </div>
    </aside>
  );
}
