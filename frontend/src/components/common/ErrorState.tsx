import { useTranslation } from 'react-i18next';

export function ErrorState({ message }: { message?: string }) {
  const { t } = useTranslation();
  return <div role="alert" className="rounded border border-rose-400/40 bg-rose-950/50 p-4 text-rose-100">{message || t('common.error')}</div>;
}
