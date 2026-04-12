import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 120000, // 2 min timeout for AI processing
  headers: { 'Content-Type': 'application/json' },
});

export const analyzeComplaint = async (complaint) => {
  const response = await api.post('/complaints/analyze', complaint);
  return response.data;
};

export const batchAnalyze = async (complaints) => {
  const response = await api.post('/complaints/batch', { complaints });
  return response.data;
};

export const getMetrics = async () => {
  const response = await api.get('/metrics');
  return response.data;
};

export const getRecentComplaints = async (n = 10) => {
  const response = await api.get(`/metrics/recent?n=${n}`);
  return response.data;
};

export const getDemoComplaints = async () => {
  const response = await api.get('/demo/complaints');
  return response.data;
};

export const getCFPBSample = async (n = 5) => {
  const response = await api.get(`/demo/cfpb-sample?n=${n}`);
  return response.data;
};

export const checkHealth = async () => {
  const response = await api.get('/health');
  return response.data;
};
