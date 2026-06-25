import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { SqlValidationPanel } from '../components/sql/SqlValidationPanel';

describe('SqlValidationPanel', () => {
  it('renders validation failures and blocked rules', () => {
    render(<SqlValidationPanel result={{ valid: false, status: 'blocked', errors: ['unknown_column'], blocked_rules: ['non_whitelisted_table'] }} />);
    expect(screen.getByText(/non_whitelisted_table/)).toBeInTheDocument();
  });
});
