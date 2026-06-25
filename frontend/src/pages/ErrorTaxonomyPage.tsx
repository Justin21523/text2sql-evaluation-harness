import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { text2sqlApi } from '../api/text2sqlApi';
import { MatrixHeatmap, SimpleBarChart } from '../components/charts/AnalysisCharts';
import { ConfigViewer } from '../components/common/ConfigViewer';

export function ErrorTaxonomyPage() {
  const { t } = useTranslation();
  const taxonomy = useQuery({ queryKey: ['error-taxonomy'], queryFn: () => text2sqlApi.errorTaxonomyAnalysis() });
  return (
    <div className="grid gap-4">
      <h2 className="text-2xl font-semibold">{t('navigation.errorTaxonomy')}</h2>
      <section className="grid gap-4 xl:grid-cols-2">
        <MatrixHeatmap title={t('taxonomy.errorByDifficulty')} matrix={taxonomy.data?.error_by_difficulty} />
        <MatrixHeatmap title={t('taxonomy.errorByTag')} matrix={taxonomy.data?.error_by_tag} />
        <MatrixHeatmap title={t('taxonomy.errorByRetrieval')} matrix={taxonomy.data?.error_by_retrieval} />
        <MatrixHeatmap title={t('taxonomy.semanticBreakdown')} matrix={taxonomy.data?.semantic_error_breakdown} />
      </section>
      <section className="grid gap-4 xl:grid-cols-2">
        <SimpleBarChart title={t('taxonomy.topFailedTables')} data={taxonomy.data?.top_failed_tables} />
        <SimpleBarChart title={t('taxonomy.topFailedColumns')} data={taxonomy.data?.top_failed_columns} />
      </section>
      <section className="app-panel">
        <h3 className="mb-3 font-semibold">{t('taxonomy.schemaMiss')}</h3>
        <ConfigViewer value={taxonomy.data?.schema_linking_miss_analysis || []} />
      </section>
    </div>
  );
}
