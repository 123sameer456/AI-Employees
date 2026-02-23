import axios from 'axios';

const API = axios.create({
  baseURL: process.env.REACT_APP_API_BASE || 'http://127.0.0.1:8000/api/v1',
  withCredentials: true,
});

// List integrations — supports ?status=active|deactive|enable and ?search=term
export const getIntegrations = (params = {}) =>
  API.get('/integrations/', { params });

// Admin: Create new integration (multipart for logo upload)
export const createIntegration = (formData) =>
  API.post('/integrations/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });

// Admin: Update integration (multipart for optional logo update)
export const updateIntegration = (id, formData) =>
  API.patch(`/integrations/${id}/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });

// Admin: Delete integration
export const deleteIntegration = (id) =>
  API.delete(`/integrations/${id}/`);

// End-user: Toggle status (enable->active, active->deactive, deactive->active)
export const toggleStatus = (id, newStatus) =>
  API.patch(`/integrations/${id}/toggle-status/`, { status: newStatus });
