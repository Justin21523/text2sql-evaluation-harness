import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { ErrorTreemap } from '../components/charts/AnalysisCharts';
import type { RunAnalysis } from '../api/types';

vi.mock('echarts-for-react/lib/core', () => ({
  default: ({ option }: { option: unknown }) => <div data-testid="echart">{JSON.stringify(option)}</div>
}));

describe('analysis charts', () => {
  it('renders the error treemap with localized title', () => {
    const analysis: RunAnalysis = {
      run: { run_id: 'run_1', benchmark_id: 'sample', template_id: 'schema_only', schema_retrieval_strategy: 'keyword', generation_adapter: 'mock', status: 'completed' },
      metrics_map: {},
      kpis: {},
      distributions: { error_type: { correct: 2, wrong_filter: 1 } },
      latency: { avg: 0, p50: 0, p90: 0, p95: 0, min: 0, max: 0, histogram: [] },
      groups: {},
      scatter: []
    };
    render(<ErrorTreemap analysis={analysis} />);
    expect(screen.getByText('錯誤類型分布')).toBeInTheDocument();
    expect(screen.getByTestId('echart')).toHaveTextContent('wrong_filter');
  });
});
