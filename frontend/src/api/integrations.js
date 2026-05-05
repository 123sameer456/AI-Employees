import axios from 'axios';

const BASE = process.env.REACT_APP_API_BASE || 'http://127.0.0.1:8000/api/v1';

const API = axios.create({
  baseURL: BASE,
  withCredentials: true,
});

// Attach token to every request
API.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Token ${token}`;
  return config;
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

// Per-account integration key management
// keyName      : the env-var name, e.g. "TAVILY_API_KEY"
// keyValue     : the secret, e.g. "tvly-..."
// integrationId: the Integration.id from the DB (required by backend to create the FK row)
export const saveIntegrationKey = (keyName, keyValue, integrationId) =>
  API.post('/auth/integration-key/', {
    key_name:       keyName,
    key_value:      keyValue,
    integration_id: integrationId,
  });

export const deleteIntegrationKey = (keyName) =>
  API.delete(`/auth/integration-key/${keyName}/`);

