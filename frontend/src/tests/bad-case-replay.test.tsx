import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { BadCaseTable } from '../components/badcases/BadCaseTable';
import { BadCaseReplayPanel } from '../components/badcases/BadCaseReplayPanel';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

describe('BadCaseReplayPanel', () => {
  it('renders bad case detail', () => {
    render(
      <QueryClientProvider client={new QueryClient()}>
        <BadCaseReplayPanel item={{ case_id: 'case_1', run_id: 'run_1', question_id: 'q_1', case_type: 'unsafe_sql', description: '', prompt_text: 'prompt', generated_sql: 'DROP TABLE orders', gold_sql: 'SELECT 1', error_message: 'blocked', replay_status: 'pending' }} />
      </QueryClientProvider>
    );
    expect(screen.getByText('case_1')).toBeInTheDocument();
  });

  it('renders bad case table rows', () => {
    render(<BadCaseTable cases={[{ case_id: 'case_2', run_id: 'run_1', question_id: 'q_2', case_type: 'schema_linking_error', description: '', prompt_text: '', generated_sql: '', gold_sql: '', error_message: '', replay_status: 'failed' }]} onSelect={() => undefined} />);
    expect(screen.getByText('schema_linking_error')).toBeInTheDocument();
  });
});
