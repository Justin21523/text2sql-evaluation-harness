import { useQuery } from '@tanstack/react-query';
import { text2sqlApi } from '../api/text2sqlApi';

export function usePromptTemplates() {
  return useQuery({ queryKey: ['prompt-templates'], queryFn: text2sqlApi.templates });
}
