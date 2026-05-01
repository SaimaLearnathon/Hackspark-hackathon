import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const api = {
  // Auth endpoints
  login: (email, password) =>
    apiClient.post('/users/login', { email, password }),
  register: (name, email, password) =>
    apiClient.post('/users/register', { name, email, password }),
  getProfile: () =>
    apiClient.get('/users/me'),
  
  // User endpoints
  getUserDiscount: (userId) =>
    apiClient.get(`/users/${userId}/discount`),
  
  // Products endpoints
  getProducts: (page = 1, limit = 20, category = null) => {
    const params = { page, limit };
    if (category) params.category = category;
    return apiClient.get('/rentals/products', { params });
  },
  getProduct: (productId) =>
    apiClient.get(`/rentals/products/${productId}`),
  
  // Availability endpoints
  getProductAvailability: (productId, from, to) =>
    apiClient.get(`/rentals/products/${productId}/availability`, {
      params: { from, to },
    }),
  
  // Rental endpoints
  getUserTopCategories: (userId, k = 5) =>
    apiClient.get(`/rentals/users/${userId}/top-categories`, { params: { k } }),
  getMergedFeed: (productIds, limit = 30) =>
    apiClient.get('/rentals/merged-feed', {
      params: { productIds: productIds.join(','), limit },
    }),
  getKthBusiestDate: (from, to, k) =>
    apiClient.get('/rentals/kth-busiest-date', { params: { from, to, k } }),
  getProductFreeStreak: (productId, year) =>
    apiClient.get(`/rentals/products/${productId}/free-streak`, {
      params: { year },
    }),
  
  // Analytics endpoints
  getPeakWindow: (from, to) =>
    apiClient.get('/analytics/peak-window', { params: { from, to } }),
  getSurgeDays: (month) =>
    apiClient.get('/analytics/surge-days', { params: { month } }),
  getRecommendations: (date, limit = 10) =>
    apiClient.get('/analytics/recommendations', { params: { date, limit } }),
  
  // Chat endpoints
  getChatSessions: () =>
    apiClient.get('/chat/sessions'),
  getChatHistory: (sessionId) =>
    apiClient.get(`/chat/${sessionId}/history`),
  sendMessage: (sessionId, message) =>
    apiClient.post('/chat', { sessionId, message }),
  deleteChatSession: (sessionId) =>
    apiClient.delete(`/chat/${sessionId}`),
};

export default apiClient;
