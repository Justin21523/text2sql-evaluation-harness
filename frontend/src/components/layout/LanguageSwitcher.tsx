import { Languages } from 'lucide-react';
import { useLocale } from '../../hooks/useLocale';

export function LanguageSwitcher() {
  const { locale, setLocale } = useLocale();
  return (
    <label className="inline-flex items-center gap-2 text-sm text-slate-300">
      <Languages className="h-4 w-4" aria-hidden="true" />
      <select
        aria-label="language"
        className="app-input py-1"
        value={locale}
        onChange={(event) => setLocale(event.target.value as 'zh-TW' | 'en-US')}
      >
        <option value="zh-TW">繁中</option>
        <option value="en-US">EN</option>
      </select>
    </label>
  );
}
