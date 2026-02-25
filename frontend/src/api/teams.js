import axios from 'axios';

const API = axios.create({
  baseURL: process.env.REACT_APP_API_BASE || 'http://127.0.0.1:8000/api/v1',
  withCredentials: true,
});

export const getTeams = (params = {}) =>
  API.get('/ai-teams/', { params });

export const createTeam = (formData) =>
  API.post('/ai-teams/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });

export const updateTeam = (id, formData) =>
  API.patch(`/ai-teams/${id}/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });

export const deleteTeam = (id) =>
  API.delete(`/ai-teams/${id}/`);

export const deleteTeamResource = (teamId, resourceId) =>
  API.delete(`/ai-teams/${teamId}/resources/${resourceId}/`);
