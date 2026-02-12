import client from './client';

export const teamsApi = {
  create: (name) =>
    client.post('/teams/', { name }),

  getCurrent: () =>
    client.get('/teams/current'),

  update: (data) =>
    client.put('/teams/current', data),

  addMember: (email, role = 'member') =>
    client.post('/teams/current/members', { email, role }),

  updateMemberRole: (memberId, role) =>
    client.put(`/teams/current/members/${memberId}/role`, { role }),

  removeMember: (memberId) =>
    client.delete(`/teams/current/members/${memberId}`),
};
