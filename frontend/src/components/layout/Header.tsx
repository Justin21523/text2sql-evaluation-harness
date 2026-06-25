import { useTranslation } from 'react-i18next';
import { LanguageSwitcher } from './LanguageSwitcher';

export function Header() {
  const { t } = useTranslation();
  return (
    <header className="flex flex-wrap items-center justify-between gap-3 border-b border-cyan-400/10 bg-slate-950/70 px-5 py-4 backdrop-blur">
      <div>
        <h1 className="text-lg font-semibold text-cyan-50">{t('app.title')}</h1>
        <p className="text-sm text-amber-300">{t('app.warning')}</p>
      </div>
      <LanguageSwitcher />
    </header>
  );
}
