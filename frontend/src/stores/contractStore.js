import { create } from 'zustand';
import { contractsApi } from '../api/contracts';

export const useContractStore = create((set, get) => ({
  contracts: [],
  currentContract: null,
  clauses: [],
  entities: [],
  pagination: { total: 0, page: 1, pageSize: 20, pages: 0 },
  loading: false,
  error: null,
  dashboard: null,

  fetchContracts: async (params = {}) => {
    set({ loading: true, error: null });
    try {
      const { data } = await contractsApi.list(params);
      set({
        contracts: data.items,
        pagination: {
          total: data.total,
          page: data.page,
          pageSize: data.page_size,
          pages: data.pages,
        },
        loading: false,
      });
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to fetch contracts', loading: false });
    }
  },

  fetchContract: async (id) => {
    set({ loading: true, error: null });
    try {
      const { data } = await contractsApi.get(id);
      set({ currentContract: data, loading: false });
      return data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to fetch contract', loading: false });
      throw err;
    }
  },

  uploadContract: async (file, title, parentId) => {
    set({ loading: true, error: null });
    try {
      const { data } = await contractsApi.upload(file, title, parentId);
      set((state) => ({
        contracts: [data, ...state.contracts],
        loading: false,
      }));
      return data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Upload failed', loading: false });
      throw err;
    }
  },

  deleteContract: async (id) => {
    try {
      await contractsApi.delete(id);
      set((state) => ({
        contracts: state.contracts.filter((c) => c.id !== id),
      }));
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Delete failed' });
      throw err;
    }
  },

  fetchClauses: async (contractId, params = {}) => {
    try {
      const { data } = await contractsApi.getClauses(contractId, params);
      set({ clauses: data });
      return data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to fetch clauses' });
    }
  },

  fetchEntities: async (contractId, params = {}) => {
    try {
      const { data } = await contractsApi.getEntities(contractId, params);
      set({ entities: data });
      return data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to fetch entities' });
    }
  },

  fetchDashboard: async () => {
    set({ loading: true });
    try {
      const { data } = await contractsApi.getDashboard();
      set({ dashboard: data, loading: false });
      return data;
    } catch (err) {
      set({ loading: false, error: err.response?.data?.detail || 'Failed to fetch dashboard' });
    }
  },

  clearCurrent: () => set({ currentContract: null, clauses: [], entities: [] }),
  clearError: () => set({ error: null }),
}));
