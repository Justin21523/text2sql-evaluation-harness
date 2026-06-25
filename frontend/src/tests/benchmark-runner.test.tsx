import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { EvaluationRunForm } from '../components/experiments/EvaluationRunForm';
import { text2sqlApi } from '../api/text2sqlApi';

vi.spyOn(text2sqlApi, 'benchmarks').mockResolvedValue([{ benchmark_id: 'sample', name: 'Retail Sample', source: 'built_in' }]);
vi.spyOn(text2sqlApi, 'templates').mockResolvedValue([{ template_id: 'schema_only', name: 'Schema Only', description: '', template_text: '' }]);

describe('EvaluationRunForm', () => {
  it('renders run controls', async () => {
    render(<QueryClientProvider client={new QueryClient()}><EvaluationRunForm /></QueryClientProvider>);
    expect(await screen.findByText('執行')).toBeInTheDocument();
  });
});
