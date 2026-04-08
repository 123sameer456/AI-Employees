import axios from 'axios';

const API_URL = 'http://127.0.0.1:8000/api/v1/auth';

export const login = async (username, password) => {
  const response = await axios.post(`${API_URL}/login/`, { username, password });
  if (response.data.token) {
    localStorage.setItem('token', response.data.token);
  }
  return response.data;
};

export const register = async (formData) => {
  const response = await axios.post(`${API_URL}/register/`, formData);
  if (response.data.token) {
    localStorage.setItem('token', response.data.token);
  }
  return response.data;
};

export const logout = () => {
  localStorage.removeItem('token');
};

export const getProfile = async () => {
  const token = localStorage.getItem('token');
  const response = await axios.get(`${API_URL}/profile/`, {
    headers: { Authorization: `Token ${token}` },
  });
  return response.data;
};

export const updateProfile = async (formData) => {
  const token = localStorage.getItem('token');
  const response = await axios.patch(`${API_URL}/profile/`, 
    formData,
    { headers: { Authorization: `Token ${token}` } }
  );
  return response.data;
};
