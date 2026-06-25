import { useQuery } from '@tanstack/react-query';
import { text2sqlApi } from '../api/text2sqlApi';

export function useSchemaCatalog(databaseId = 'retail_sample') {
  return useQuery({ queryKey: ['schema-catalog', databaseId], queryFn: () => text2sqlApi.tables(databaseId) });
}
