import client from './client';

export const analysisApi = {
  analyze: (contractId) =>
    client.post(`/analysis/${contractId}`, {}, { timeout: 120000 }),

  getStatus: (contractId) =>
    client.get(`/analysis/${contractId}/status`),

  getResults: (contractId) =>
    client.get(`/analysis/${contractId}`),

  getRiskSummary: (contractId) =>
    client.get(`/analysis/${contractId}/risk`),
};
