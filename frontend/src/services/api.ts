import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || '';

export const api = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      const refresh = localStorage.getItem('refresh_token');
      if (refresh) {
        try {
          const { data } = await axios.post(`${API_URL}/api/auth/refresh`, { refresh });
          localStorage.setItem('access_token', data.tokens.access);
          localStorage.setItem('refresh_token', data.tokens.refresh);
          original.headers.Authorization = `Bearer ${data.tokens.access}`;
          return api(original);
        } catch {
          localStorage.clear();
          window.location.href = '/login';
        }
      }
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  register: (data: Record<string, string>) => api.post('/api/auth/register', data),
  login: (data: { email: string; password: string }) => api.post('/api/auth/login', data),
  profile: () => api.get('/api/auth/profile'),
  updateProfile: (data: Record<string, string>) => api.put('/api/auth/profile', data),
  forgotPassword: (email: string) => api.post('/api/auth/forgot-password', { email }),
  resetPassword: (token: string, password: string) =>
    api.post('/api/auth/reset-password', { token, password }),
};

export const jobsApi = {
  list: (params?: Record<string, string>) => api.get('/api/jobs/', { params }),
  get: (id: string) => api.get(`/api/jobs/${id}`),
  create: (data: Record<string, unknown>) => api.post('/api/jobs/', data),
  update: (id: string, data: Record<string, unknown>) => api.put(`/api/jobs/${id}`, data),
  delete: (id: string) => api.delete(`/api/jobs/${id}`),
  archive: (id: string) => api.post(`/api/jobs/${id}/archive`),
};

export const candidatesApi = {
  list: (params?: Record<string, string | string[]>) => api.get('/api/candidates', { params }),
  get: (id: string) => api.get(`/api/candidate/${id}`),
  upload: (files: File[], jobId?: string) => {
    const form = new FormData();
    files.forEach((f) => form.append('files', f));
    if (jobId) form.append('job_id', jobId);
    return api.post('/api/resume/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  match: (candidateId: string, jobId: string) =>
    api.post('/api/match', { candidate_id: candidateId, job_id: jobId }),
  updateStatus: (id: string, status: string) =>
    api.patch(`/api/candidate/${id}`, { status }),
};

export const analyticsApi = {
  dashboard: () => api.get('/api/dashboard'),
  analytics: () => api.get('/api/analytics'),
};

export const aiApi = {
  interviewQuestions: (data: Record<string, unknown>) =>
    api.post('/api/interview/questions', data),
  resumeImprove: (candidateId: string) =>
    api.post('/api/resume/improve', { candidate_id: candidateId }),
  jobMatch: (jobId: string) => api.post('/api/job/match', { job_id: jobId }),
  semanticSearch: (query: string, topK?: number) =>
    api.post('/api/search/semantic', { query, top_k: topK || 10 }),
  chatbot: (question: string) => api.post('/api/chatbot', { question }),
};
