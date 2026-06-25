import { useTranslation } from 'react-i18next';
import { SchemaExplorer } from '../components/catalog/SchemaExplorer';

export function SchemaExplorerPage() {
  const { t } = useTranslation();
  return <div className="grid gap-4"><h2 className="text-2xl font-semibold">{t('navigation.schemaExplorer')}</h2><SchemaExplorer /></div>;
}
