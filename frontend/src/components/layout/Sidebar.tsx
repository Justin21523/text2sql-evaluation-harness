import { NavLink } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { BarChart3, BookOpen, FileText, Gauge, LayoutDashboard, PlayCircle, Repeat2, ScrollText, Shield, Split, TableProperties, Telescope } from 'lucide-react';

const items = [
  ['/', 'navigation.overview', LayoutDashboard],
  ['/runner', 'navigation.benchmarkRunner', PlayCircle],
  ['/schema', 'navigation.schemaExplorer', TableProperties],
  ['/prompts', 'navigation.promptTemplates', FileText],
  ['/safety', 'navigation.sqlSafetyLab', Shield],
  ['/results', 'navigation.evaluationResults', BarChart3],
  ['/ablation', 'navigation.ablationDashboard', Split],
  ['/bad-cases', 'navigation.badCaseReplay', Gauge],
  ['/taxonomy', 'navigation.errorTaxonomy', BarChart3],
  ['/reports', 'navigation.reportBuilder', ScrollText],
  ['/observability', 'navigation.modelObservability', Telescope],
  ['/regression', 'navigation.regressionSuites', Repeat2],
  ['/metrics', 'navigation.metricGlossary', BookOpen]
] as const;

export function Sidebar() {
  const { t } = useTranslation();
  return (
    <aside className="w-full border-b border-cyan-400/10 bg-slate-950/80 backdrop-blur md:min-h-screen md:w-72 md:border-b-0 md:border-r">
      <nav className="grid gap-1 p-3">
        {items.map(([to, key, Icon]) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex items-center gap-2 rounded-md px-3 py-2 text-sm ${isActive ? 'bg-cyan-400/15 text-cyan-100 ring-1 ring-cyan-300/20' : 'text-slate-300 hover:bg-slate-900 hover:text-cyan-100'}`
            }
          >
            <Icon className="h-4 w-4" aria-hidden="true" />
            {t(key)}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
