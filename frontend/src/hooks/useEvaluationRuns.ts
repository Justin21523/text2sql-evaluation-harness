import { useQuery } from '@tanstack/react-query';
import { text2sqlApi } from '../api/text2sqlApi';

export function useEvaluationRuns() {
  return useQuery({ queryKey: ['runs'], queryFn: text2sqlApi.runs, refetchInterval: 3000 });
}
