import { create } from 'zustand';
import { analysisApi } from '../api/analysis';
import { comparisonApi } from '../api/comparison';
import { reportsApi } from '../api/reports';

export const useAnalysisStore = create((set) => ({
  analysisResult: null,
  comparisonResult: null,
  reportResult: null,
  analyzing: false,
  comparing: false,
  generatingReport: false,
  error: null,

  analyzeContract: async (contractId) => {
    set({ analyzing: true, error: null, analysisResult: null });
    try {
      const { data } = await analysisApi.analyze(contractId);
      set({ analysisResult: data, analyzing: false });
      return data;
    } catch (err) {
      const message = err.response?.data?.detail || 'Analysis failed';
      set({ error: message, analyzing: false });
      throw new Error(message);
    }
  },

  fetchAnalysis: async (contractId) => {
    set({ analyzing: true, error: null });
    try {
      const { data } = await analysisApi.getResults(contractId);
      set({ analysisResult: data, analyzing: false });
      return data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to fetch analysis', analyzing: false });
      throw err;
    }
  },

  compareContracts: async (contractIdA, contractIdB) => {
    set({ comparing: true, error: null, comparisonResult: null });
    try {
      const { data } = await comparisonApi.compare(contractIdA, contractIdB);
      set({ comparisonResult: data, comparing: false });
      return data;
    } catch (err) {
      const message = err.response?.data?.detail || 'Comparison failed';
      set({ error: message, comparing: false });
      throw new Error(message);
    }
  },

  generateReport: async (contractId, options) => {
    set({ generatingReport: true, error: null });
    try {
      const { data } = await reportsApi.generate(contractId, options);
      set({ reportResult: data, generatingReport: false });
      return data;
    } catch (err) {
      const message = err.response?.data?.detail || 'Report generation failed';
      set({ error: message, generatingReport: false });
      throw new Error(message);
    }
  },

  downloadReport: async (filename) => {
    try {
      const response = await reportsApi.download(filename);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', filename);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      set({ error: 'Download failed' });
    }
  },

  clearResults: () => set({ analysisResult: null, comparisonResult: null, reportResult: null }),
  clearError: () => set({ error: null }),
}));
