import client from './client';

export const authApi = {
  login: (email, password) =>
    client.post('/auth/login', { email, password }),

  register: (data) =>
    client.post('/auth/register', data),

  getMe: () =>
    client.get('/auth/me'),

  updateProfile: (data) =>
    client.put('/auth/me', data),

  changePassword: (currentPassword, newPassword) =>
    client.post('/auth/change-password', {
      current_password: currentPassword,
      new_password: newPassword,
    }),

  refreshToken: (refreshToken) =>
    client.post('/auth/refresh', { refresh_token: refreshToken }),
};
