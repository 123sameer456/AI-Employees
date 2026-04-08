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


export const askAgent = (chatKey, message, history) =>
  API.post(`/chat/${chatKey}/agent-reply/`, { message, history });