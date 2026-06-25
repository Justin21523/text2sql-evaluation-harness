import { useTranslation } from 'react-i18next';
import type { ValidationResponse } from '../../api/types';
import { StatusBadge } from '../common/StatusBadge';

export function SqlValidationPanel({ result }: { result?: ValidationResponse }) {
  const { t } = useTranslation();
  if (!result) return null;
  return (
    <div className="app-card">
      <StatusBadge status={result.valid ? 'valid' : 'blocked'} />
      <h3 className="mt-3 font-semibold">{result.valid ? t('sql.validationPassed') : t('sql.validationFailed')}</h3>
      <div className="mt-3 text-sm text-slate-300">{t('sql.blockedRules')}: {result.blocked_rules.join(', ') || '-'}</div>
      <div className="mt-1 text-sm text-slate-300">{result.errors.join(', ')}</div>
    </div>
  );
}
