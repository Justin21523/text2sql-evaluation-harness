import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { ErrorState } from '../components/common/ErrorState';

describe('ErrorState', () => {
  it('renders alert', () => {
    render(<ErrorState message="API down" />);
    expect(screen.getByRole('alert')).toHaveTextContent('API down');
  });
});
