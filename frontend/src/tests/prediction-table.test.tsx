import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { PredictionTable } from '../components/experiments/PredictionTable';
import type { Prediction } from '../api/types';

const prediction: Prediction = {
  prediction_id: 'pred_1',
  run_id: 'run_1',
  question_id: 'q_001',
  question: 'Top products?',
  gold_sql: 'SELECT 1',
  generated_sql: 'SELECT 1',
  validation_status: 'valid',
  validation_errors: [],
  execution_status: 'success',
  latency_ms: 12,
  prompt_text: 'prompt',
  retrieved_tables: ['orders'],
  retrieved_columns: ['orders.order_id'],
  error_type: '',
  execution_error: '',
  difficulty: 'easy',
  tags: []
};

describe('PredictionTable', () => {
  it('renders prediction rows', () => {
    render(<PredictionTable predictions={[prediction]} onSelect={vi.fn()} />);
    expect(screen.getByText('q_001')).toBeInTheDocument();
    expect(screen.getByText('Top products?')).toBeInTheDocument();
  });
});
