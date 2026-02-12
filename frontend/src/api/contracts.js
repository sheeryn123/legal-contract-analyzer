import client from './client';

export const contractsApi = {
  list: (params = {}) =>
    client.get('/contracts/', { params }),

  get: (id) =>
    client.get(`/contracts/${id}`),

  upload: (file, title, parentId = null) => {
    const formData = new FormData();
    formData.append('file', file);
    if (title) formData.append('title', title);
    if (parentId) formData.append('parent_id', parentId);
    return client.post('/contracts/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 60000,
    });
  },

  update: (id, data) =>
    client.put(`/contracts/${id}`, data),

  delete: (id) =>
    client.delete(`/contracts/${id}`),

  getVersions: (id) =>
    client.get(`/contracts/${id}/versions`),

  getDashboard: () =>
    client.get('/contracts/dashboard'),

  getClauses: (contractId, params = {}) =>
    client.get(`/clauses/contract/${contractId}`, { params }),

  getEntities: (contractId, params = {}) =>
    client.get(`/clauses/contract/${contractId}/entities`, { params }),

  getClauseSummary: (contractId) =>
    client.get(`/clauses/contract/${contractId}/summary`),
};
