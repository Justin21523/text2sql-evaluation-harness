import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { text2sqlApi } from '../../api/text2sqlApi';
import type { Run } from '../../api/types';
import { StatusBadge } from '../common/StatusBadge';

export function RunStatusCard({ run }: { run: Run }) {
  const { t } = useTranslation();
  const client = useQueryClient();
  const progress = useQuery({
    queryKey: ['run-progress', run.run_id],
    queryFn: () => text2sqlApi.runProgress(run.run_id),
    refetchInterval: ['queued', 'running'].includes(run.status) ? 1500 : false
  });
  const events = useQuery({
    queryKey: ['run-events', run.run_id],
    queryFn: () => text2sqlApi.runEvents(run.run_id),
    refetchInterval: ['queued', 'running'].includes(run.status) ? 1500 : false
  });
  const cancel = useMutation({
    mutationFn: () => text2sqlApi.cancelRun(run.run_id),
    onSuccess: () => {
      void client.invalidateQueries({ queryKey: ['runs'] });
      void client.invalidateQueries({ queryKey: ['run-progress', run.run_id] });
    }
  });
  const current = progress.data || run;
  const pct = Math.round((current.progress || 0) * 100);
  return (
    <div className="app-panel grid gap-3">
      <div className="flex items-center justify-between gap-3">
        <div>
          <div className="font-mono text-xs text-slate-400">{run.run_id}</div>
          <div className="font-semibold">{run.template_id} · {run.schema_retrieval_strategy} · {run.generation_adapter}</div>
        </div>
        <StatusBadge status={current.status} />
      </div>
      <div>
        <div className="mb-1 flex justify-between text-xs text-slate-400">
          <span>{t('runner.progress')}</span>
          <span>{current.completed_questions || 0}/{current.total_questions || 0}</span>
        </div>
        <div className="h-2 overflow-hidden rounded bg-slate-800">
          <div className="h-full bg-emerald-400" style={{ width: `${pct}%` }} />
        </div>
      </div>
      {['queued', 'running'].includes(current.status) && (
        <button className="app-button-secondary w-fit" disabled={cancel.isPending} onClick={() => cancel.mutate()}>
          {t('runner.cancelRun')}
        </button>
      )}
      <div className="max-h-36 overflow-auto rounded bg-slate-950/70 p-2 text-xs">
        {(events.data || []).slice(-6).map((event) => (
          <div key={event.event_id} className="grid grid-cols-[120px_1fr] gap-2 py-1">
            <span className="font-mono text-slate-400">{event.event_type}</span>
            <span>{event.message}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
