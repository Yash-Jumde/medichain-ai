import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth API
export const authAPI = {
  register: async (data) => {
    const response = await api.post('/auth/register', data);
    if (response.data.access_token) {
      localStorage.setItem('access_token', response.data.access_token);
    }
    return response.data;
  },
  login: async (data) => {
    const response = await api.post('/auth/login', data);
    if (response.data.access_token) {
      localStorage.setItem('access_token', response.data.access_token);
    }
    return response.data;
  },
  logout: () => {
    localStorage.removeItem('access_token');
  },
  getCurrentUser: async () => {
    const response = await api.get('/auth/me');
    return response.data;
  },
  isAuthenticated: () => {
    return !!localStorage.getItem('access_token');
  },
};

// Patient API
export const patientAPI = {
  create: async (data) => {
    const response = await api.post('/patients', data);
    return response.data;
  },
  get: async (id) => {
    const response = await api.get(`/patients/${id}`);
    return response.data;
  },
  getHistory: async (id) => {
    const response = await api.get(`/patients/${id}/history`);
    return response.data;
  },
  addHistory: async (id, entry) => {
    const response = await api.post(`/patients/${id}/history`, entry);
    return response.data;
  },
};

// Consultation API
export const consultationAPI = {
  start: async (patientId, message = '') => {
    const response = await api.post('/consultations/start', {
      patient_id: patientId,
      message: message || 'I need medical consultation',
      language: 'en',
    });
    return response.data;
  },
  continue: async (consultationId, message) => {
    const response = await api.post('/consultations/continue', {
      consultation_id: consultationId,
      message,
    });
    return response.data;
  },
  get: async (id) => {
    const response = await api.get(`/consultations/${id}`);
    return response.data;
  },
};

// Emergency API
export const emergencyAPI = {
  check: async (text) => {
    const response = await api.post('/emergency/check', { text });
    return response.data;
  },
};

// Medication API
export const medicationAPI = {
  check: async (data) => {
    const response = await api.post('/medications/check', data);
    return response.data;
  },
  getInfo: async (name) => {
    const response = await api.get(`/medications/info/${name}`);
    return response.data;
  },
};

// Doctor Finder API
export const doctorAPI = {
  findNearby: async (location, specialty) => {
    const response = await api.post('/doctors/find', { 
      location, 
      specialty,
      radius: 5000  // 5km radius
    });
    return response.data;
  },
};

// Reports API
export const reportAPI = {
  generate: async (consultationId) => {
    const response = await api.get(`/reports/${consultationId}`, { 
      responseType: 'blob' 
    });
    return response.data;
  },
};

// Health Check
export const healthCheck = () => api.get('/health');

export default api;
