import { useQuery } from '@tanstack/react-query';
import { text2sqlApi } from '../api/text2sqlApi';

export function useBenchmarks() {
  return useQuery({ queryKey: ['benchmarks'], queryFn: text2sqlApi.benchmarks });
}
