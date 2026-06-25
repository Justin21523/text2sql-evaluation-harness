import { useQuery } from '@tanstack/react-query';
import { text2sqlApi } from '../api/text2sqlApi';

export function useBadCases(filters?: { run_id?: string; case_type?: string; replay_status?: string; difficulty?: string; tag?: string; table?: string; semantic_error_type?: string }) {
  return useQuery({ queryKey: ['bad-cases', filters], queryFn: () => text2sqlApi.badCases(filters) });
}
