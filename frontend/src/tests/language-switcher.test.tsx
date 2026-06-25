import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { LanguageSwitcher } from '../components/layout/LanguageSwitcher';

describe('LanguageSwitcher', () => {
  it('stores the selected locale', async () => {
    render(<LanguageSwitcher />);
    await userEvent.selectOptions(screen.getByLabelText('language'), 'en-US');
    expect(localStorage.getItem('locale')).toBe('en-US');
  });
});
