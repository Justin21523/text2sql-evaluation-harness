import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import type { BadCase, ReplayResult } from '../../api/types';
import { text2sqlApi } from '../../api/text2sqlApi';
import { PromptReplayDiff } from './PromptReplayDiff';

export function BadCaseReplayPanel({ item }: { item?: BadCase }) {
  const { t } = useTranslation();
  const [result, setResult] = useState<ReplayResult>();
  const [notes, setNotes] = useState(item?.notes || '');
  const [rootCause, setRootCause] = useState(item?.root_cause || '');
  const client = useQueryClient();
  const mutation = useMutation({
    mutationFn: text2sqlApi.replayBadCase,
    onSuccess: (data) => {
      setResult(data);
      void client.invalidateQueries({ queryKey: ['bad-cases'] });
    }
  });
  const review = useMutation({
    mutationFn: (review_status: string) => {
      if (!item) throw new Error('missing bad case');
      return text2sqlApi.reviewBadCase(item.case_id, { review_status, notes, root_cause: rootCause });
    },
    onSuccess: () => void client.invalidateQueries({ queryKey: ['bad-cases'] })
  });
  const regression = useMutation({
    mutationFn: (is_regression: boolean) => {
      if (!item) throw new Error('missing bad case');
      return text2sqlApi.markBadCaseRegression(item.case_id, { is_regression });
    },
    onSuccess: () => void client.invalidateQueries({ queryKey: ['bad-cases'] })
  });
  useEffect(() => {
    setNotes(item?.notes || '');
    setRootCause(item?.root_cause || '');
  }, [item?.case_id, item?.notes, item?.root_cause]);
  if (!item) return null;
  return (
    <aside className="app-panel sticky top-4">
      <h2 className="text-lg font-semibold">{item.case_id}</h2>
      <p className="text-sm text-slate-400">{item.error_message}</p>
      <button className="app-button-primary my-3 text-sm" onClick={() => mutation.mutate(item.case_id)}>{t('navigation.badCaseReplay')}</button>
      {result && <pre className="code-panel mb-3">{JSON.stringify(result, null, 2)}</pre>}
      <div className="mb-3 rounded bg-slate-950/60 p-3 text-sm">
        <div>{t('badCases.caseType')}: {item.case_type}</div>
        <div>{t('badCases.replayStatus')}: {item.replay_status}</div>
        <div>{t('badCases.reviewStatus')}: {item.review_status || 'open'}</div>
        <div>{t('badCases.rootCause')}: {item.root_cause || '-'}</div>
        <div>{t('badCases.regression')}: {item.is_regression ? 'yes' : 'no'}</div>
      </div>
      <div className="mb-3 grid gap-2">
        <select className="app-input text-sm" value={rootCause} onChange={(event) => setRootCause(event.target.value)}>
          <option value="">{t('badCases.rootCause')}</option>
          <option value="prompt">{t('badCases.needsPrompt')}</option>
          <option value="schema">{t('badCases.needsSchema')}</option>
          <option value="model">{t('badCases.needsModel')}</option>
          <option value="retrieval">retrieval</option>
          <option value="validation">validation</option>
        </select>
        <textarea className="min-h-20 rounded border border-slate-700 bg-slate-950 p-2 text-sm" value={notes} onChange={(event) => setNotes(event.target.value)} />
        <div className="flex flex-wrap gap-2">
          {['reviewed', 'ignored', 'fixed', 'needs_prompt', 'needs_schema', 'needs_model'].map((status) => <button key={status} className="app-button-secondary px-2 py-1 text-xs" onClick={() => review.mutate(status)}>{status}</button>)}
          <button className="app-button-primary px-2 py-1 text-xs" onClick={() => regression.mutate(!item.is_regression)}>{item.is_regression ? t('badCases.unmarkRegression') : t('badCases.markRegression')}</button>
        </div>
      </div>
      {!!item.review_history?.length && <div className="mb-3 rounded border border-slate-800 p-3"><h3 className="mb-2 text-sm font-semibold">{t('badCases.reviewHistory')}</h3><div className="grid gap-2 text-xs text-slate-300">{item.review_history.map((entry, index) => <div key={index} className="rounded bg-slate-950/70 p-2">{entry.review_status} · {entry.root_cause || '-'} · {entry.notes || '-'}</div>)}</div></div>}
      <PromptReplayDiff prompt={item.prompt_text} generated={item.generated_sql} gold={item.gold_sql} />
    </aside>
  );
}
