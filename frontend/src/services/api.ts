import axios from 'axios';

const isProduction = import.meta.env.PROD;
const DEFAULT_API_URL = isProduction 
  ? 'https://reunite-qcso.vercel.app/api' 
  : 'http://127.0.0.1:8000/api';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || DEFAULT_API_URL;

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (
      error.response?.status === 401 &&
      originalRequest &&
      !originalRequest._retry &&
      !String(originalRequest.url || '').includes('/auth/login') &&
      !String(originalRequest.url || '').includes('/auth/refresh')
    ) {
      const refresh = localStorage.getItem('refresh_token');
      if (refresh) {
        originalRequest._retry = true;
        try {
          const res = await axios.post(`${API_BASE_URL}/v1/auth/refresh/`, { refresh });
          const newAccess = res.data?.access;
          if (newAccess) {
            localStorage.setItem('access_token', newAccess);
            api.defaults.headers.common['Authorization'] = `Bearer ${newAccess}`;
            originalRequest.headers.Authorization = `Bearer ${newAccess}`;
            return api(originalRequest);
          }
        } catch {
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          delete api.defaults.headers.common['Authorization'];
        }
      }
    }
    return Promise.reject(error);
  }
);

export function extractApiError(err: any, fallback = 'Something went wrong. Please try again.'): string {
  const data = err?.response?.data;
  if (!data) return err?.message || fallback;
  if (typeof data === 'string') return data;
  if (typeof data.detail === 'string') return data.detail;
  if (Array.isArray(data.detail) && data.detail.length > 0) return String(data.detail[0]);
  if (Array.isArray(data.non_field_errors) && data.non_field_errors.length > 0) {
    return String(data.non_field_errors[0]);
  }
  const firstKey = Object.keys(data)[0];
  if (firstKey) {
    const val = data[firstKey];
    if (Array.isArray(val) && val.length > 0) return `${firstKey}: ${val[0]}`;
    if (typeof val === 'string') return `${firstKey}: ${val}`;
  }
  return fallback;
}

export default api;
