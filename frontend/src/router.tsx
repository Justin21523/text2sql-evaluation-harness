import { lazy, Suspense } from 'react';
import type { ReactNode } from 'react';
import { createBrowserRouter } from 'react-router-dom';
import App from './App';
import { LoadingState } from './components/common/LoadingState';

const OverviewPage = lazy(() => import('./pages/OverviewPage').then((module) => ({ default: module.OverviewPage })));
const BenchmarkRunnerPage = lazy(() => import('./pages/BenchmarkRunnerPage').then((module) => ({ default: module.BenchmarkRunnerPage })));
const SchemaExplorerPage = lazy(() => import('./pages/SchemaExplorerPage').then((module) => ({ default: module.SchemaExplorerPage })));
const PromptTemplatesPage = lazy(() => import('./pages/PromptTemplatesPage').then((module) => ({ default: module.PromptTemplatesPage })));
const SqlSafetyLabPage = lazy(() => import('./pages/SqlSafetyLabPage').then((module) => ({ default: module.SqlSafetyLabPage })));
const EvaluationResultsPage = lazy(() => import('./pages/EvaluationResultsPage').then((module) => ({ default: module.EvaluationResultsPage })));
const AblationDashboardPage = lazy(() => import('./pages/AblationDashboardPage').then((module) => ({ default: module.AblationDashboardPage })));
const BadCaseReplayPage = lazy(() => import('./pages/BadCaseReplayPage').then((module) => ({ default: module.BadCaseReplayPage })));
const MetricGlossaryPage = lazy(() => import('./pages/MetricGlossaryPage').then((module) => ({ default: module.MetricGlossaryPage })));
const ErrorTaxonomyPage = lazy(() => import('./pages/ErrorTaxonomyPage').then((module) => ({ default: module.ErrorTaxonomyPage })));
const ReportBuilderPage = lazy(() => import('./pages/ReportBuilderPage').then((module) => ({ default: module.ReportBuilderPage })));
const ModelObservabilityPage = lazy(() => import('./pages/ModelObservabilityPage').then((module) => ({ default: module.ModelObservabilityPage })));
const RegressionSuitePage = lazy(() => import('./pages/RegressionSuitePage').then((module) => ({ default: module.RegressionSuitePage })));
const NotFoundPage = lazy(() => import('./pages/NotFoundPage').then((module) => ({ default: module.NotFoundPage })));

function page(element: ReactNode) {
  return <Suspense fallback={<LoadingState />}>{element}</Suspense>;
}

export const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    children: [
      { index: true, element: page(<OverviewPage />) },
      { path: 'runner', element: page(<BenchmarkRunnerPage />) },
      { path: 'schema', element: page(<SchemaExplorerPage />) },
      { path: 'prompts', element: page(<PromptTemplatesPage />) },
      { path: 'safety', element: page(<SqlSafetyLabPage />) },
      { path: 'results', element: page(<EvaluationResultsPage />) },
      { path: 'ablation', element: page(<AblationDashboardPage />) },
      { path: 'bad-cases', element: page(<BadCaseReplayPage />) },
      { path: 'taxonomy', element: page(<ErrorTaxonomyPage />) },
      { path: 'reports', element: page(<ReportBuilderPage />) },
      { path: 'observability', element: page(<ModelObservabilityPage />) },
      { path: 'regression', element: page(<RegressionSuitePage />) },
      { path: 'metrics', element: page(<MetricGlossaryPage />) },
      { path: '*', element: page(<NotFoundPage />) }
    ]
  }
]);
