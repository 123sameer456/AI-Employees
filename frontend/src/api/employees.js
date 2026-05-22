import axios from 'axios';

const API = axios.create({
  baseURL: process.env.REACT_APP_API_BASE || 'http://127.0.0.1:8000/api/v1',
  withCredentials: true,
});

API.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Token ${token}`;
  return config;
});

export const getEmployees = (params = {}) =>
  API.get('/ai-employees/', { params });

export const createEmployee = (formData) =>
  API.post('/ai-employees/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });

export const updateEmployee = (id, data, isMultipart = true) =>
  API.patch(`/ai-employees/${id}/`, data, {
    headers: isMultipart ? { 'Content-Type': 'multipart/form-data' } : { 'Content-Type': 'application/json' },
  });

export const deleteEmployee = (id) =>
  API.delete(`/ai-employees/${id}/`);
