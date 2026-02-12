import client from './client';

export const reportsApi = {
  generate: (contractId, options = {}) =>
    client.post('/reports/generate', {
      contract_id: contractId,
      include_clauses: options.includeClauses ?? true,
      include_entities: options.includeEntities ?? true,
      include_risk_analysis: options.includeRiskAnalysis ?? true,
      include_recommendations: options.includeRecommendations ?? true,
      format: 'pdf',
    }),

  download: (filename) =>
    client.get(`/reports/download/${filename}`, {
      responseType: 'blob',
    }),
};
