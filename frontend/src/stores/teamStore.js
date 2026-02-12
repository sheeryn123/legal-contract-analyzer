import { create } from 'zustand';
import { teamsApi } from '../api/teams';

export const useTeamStore = create((set) => ({
  team: null,
  members: [],
  loading: false,
  error: null,

  fetchTeam: async () => {
    set({ loading: true, error: null });
    try {
      const { data } = await teamsApi.getCurrent();
      set({ team: data, members: data.members || [], loading: false });
      return data;
    } catch (err) {
      set({ loading: false, error: err.response?.data?.detail || 'Failed to fetch team' });
    }
  },

  createTeam: async (name) => {
    set({ loading: true, error: null });
    try {
      const { data } = await teamsApi.create(name);
      set({ team: data, loading: false });
      return data;
    } catch (err) {
      set({ loading: false, error: err.response?.data?.detail || 'Failed to create team' });
      throw err;
    }
  },

  updateTeam: async (updateData) => {
    set({ loading: true, error: null });
    try {
      const { data } = await teamsApi.update(updateData);
      set({ team: data, loading: false });
      return data;
    } catch (err) {
      set({ loading: false, error: err.response?.data?.detail || 'Failed to update team' });
      throw err;
    }
  },

  addMember: async (email, role) => {
    set({ loading: true, error: null });
    try {
      const { data } = await teamsApi.addMember(email, role);
      set((state) => ({
        members: [...state.members, data],
        loading: false,
      }));
      return data;
    } catch (err) {
      set({ loading: false, error: err.response?.data?.detail || 'Failed to add member' });
      throw err;
    }
  },

  updateMemberRole: async (memberId, role) => {
    try {
      await teamsApi.updateMemberRole(memberId, role);
      set((state) => ({
        members: state.members.map((m) =>
          m.id === memberId ? { ...m, role } : m
        ),
      }));
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to update role' });
      throw err;
    }
  },

  removeMember: async (memberId) => {
    try {
      await teamsApi.removeMember(memberId);
      set((state) => ({
        members: state.members.filter((m) => m.id !== memberId),
      }));
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to remove member' });
      throw err;
    }
  },

  clearError: () => set({ error: null }),
}));
