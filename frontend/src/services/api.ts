import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

export async function fetchDashboardMetrics() {
  const { data } = await api.get('/evaluation');
  return data.metrics;
}

export async function fetchExplainability() {
  const { data } = await api.get('/evaluation');
  return data.global_shap;
}

export async function predictChurn(payload: Record<string, unknown>) {
  const { data } = await api.post('/predict', payload);
  return data.prediction;
}

export async function fetchSegmentation() {
  const { data } = await api.get('/segments');
  return data.segments;
}

export async function fetchMonitoring() {
  const [healthRes, modelRes, metricsRes] = await Promise.all([
    api.get('/health'),
    api.get('/model_info'),
    api.get('/metrics')
  ]);
  
  return {
    health: healthRes.data,
    model: modelRes.data,
    metrics: metricsRes.data
  };
}
