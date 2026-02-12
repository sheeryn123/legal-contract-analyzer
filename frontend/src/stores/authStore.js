import { create } from 'zustand';
import { authApi } from '../api/auth';

export const useAuthStore = create((set, get) => ({
  user: JSON.parse(localStorage.getItem('user') || 'null'),
  token: localStorage.getItem('access_token'),
  loading: false,
  error: null,

  login: async (email, password) => {
    set({ loading: true, error: null });
    try {
      const { data } = await authApi.login(email, password);
      localStorage.setItem('access_token', data.access_token);
      localStorage.setItem('refresh_token', data.refresh_token);
      localStorage.setItem('user', JSON.stringify(data.user));
      set({ user: data.user, token: data.access_token, loading: false });
      return data;
    } catch (err) {
      const message = err.response?.data?.detail || 'Login failed';
      set({ error: message, loading: false });
      throw new Error(message);
    }
  },

  register: async (formData) => {
    set({ loading: true, error: null });
    try {
      const { data } = await authApi.register(formData);
      localStorage.setItem('access_token', data.access_token);
      localStorage.setItem('refresh_token', data.refresh_token);
      localStorage.setItem('user', JSON.stringify(data.user));
      set({ user: data.user, token: data.access_token, loading: false });
      return data;
    } catch (err) {
      const message = err.response?.data?.detail || 'Registration failed';
      set({ error: message, loading: false });
      throw new Error(message);
    }
  },

  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    set({ user: null, token: null, error: null });
  },

  fetchUser: async () => {
    try {
      const { data } = await authApi.getMe();
      localStorage.setItem('user', JSON.stringify(data));
      set({ user: data });
    } catch (err) {
      get().logout();
    }
  },

  updateProfile: async (profileData) => {
    set({ loading: true, error: null });
    try {
      const { data } = await authApi.updateProfile(profileData);
      localStorage.setItem('user', JSON.stringify(data));
      set({ user: data, loading: false });
      return data;
    } catch (err) {
      set({ loading: false, error: err.response?.data?.detail || 'Update failed' });
      throw err;
    }
  },

  clearError: () => set({ error: null }),
}));
