import { describe, expect, it } from 'vitest';

import { apiClient, authenticatedUrl } from '../api/client';

describe('api client configuration', () => {
  it('does not duplicate the API prefix from production env', () => {
    expect(apiClient.defaults.baseURL).toBe('http://localhost:8000/api/v1');
    expect(apiClient.defaults.baseURL).not.toContain('/api/v1/api/v1');
  });

  it('builds authenticated download URLs from the normalized base URL', () => {
    expect(authenticatedUrl('/reports/runs/run_1.md')).toBe('http://localhost:8000/api/v1/reports/runs/run_1.md');
  });
});
