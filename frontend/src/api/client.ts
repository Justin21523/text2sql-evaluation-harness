import axios from 'axios';

const normalizeBaseUrl = (value?: string) => {
  const raw = (value || 'http://localhost:8000').replace(/\/+$/, '');
  return raw.endsWith('/api/v1') ? raw : `${raw}/api/v1`;
};

export const apiBaseUrl = normalizeBaseUrl(import.meta.env.VITE_API_BASE_URL);
export const apiToken = import.meta.env.VITE_API_TOKEN || '';

export const authenticatedUrl = (path: string) => {
  const url = `${apiBaseUrl}${path.startsWith('/') ? path : `/${path}`}`;
  if (!apiToken) return url;
  const separator = url.includes('?') ? '&' : '?';
  return `${url}${separator}api_token=${encodeURIComponent(apiToken)}`;
};

export const apiClient = axios.create({
  baseURL: apiBaseUrl
});

apiClient.interceptors.request.use((config) => {
  if (apiToken) config.headers['x-api-token'] = apiToken;
  return config;
});
