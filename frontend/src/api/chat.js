import axios from 'axios';

const API = axios.create({
  baseURL: process.env.REACT_APP_API_BASE || 'http://127.0.0.1:8000/api/v1',
  withCredentials: true,
});

API.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Token ${token}`;
  }
  return config;
});

// chat_key format: "employee_3" or "team_1"
export const getMessages = (chatKey) =>
  API.get(`/chat/${chatKey}/messages/`);

export const saveMessages = (chatKey, messages) =>
  API.post(`/chat/${chatKey}/messages/`, { messages });


// employeeId is the DB id of the AIEmployee — sent so the backend can build
// a dynamic system prompt and filter MCP tools to only those the employee is
// allowed to use.
export const askAgent = (chatKey, message, history, employeeId) =>
  API.post(`/chat/${chatKey}/agent-reply/`, {
    message,
    history,
    ...(employeeId !== undefined && { employee_id: employeeId }),
  });

// Team Group Chat — sends to the multi-agent team orchestrator
export const askTeamAgent = (chatKey, message, history, mode, mentionedEmployeeIds, teamId) =>
  API.post(`/chat/${chatKey}/team-reply/`, {
    message,
    history,
    mode,                          // "mention" | "autonomous"
    mentioned_employee_ids: mentionedEmployeeIds,
    team_id: teamId,
  });