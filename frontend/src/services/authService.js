import api from './api';

export const authService = {
  login: async (email, password) => {
    const { data } = await api.post('/auth/login', { email, password });
    if (data.success) {
      localStorage.setItem('token', data.data.token);
      localStorage.setItem('user', JSON.stringify(data.data.user));
      localStorage.removeItem('role');
    }
    return data;
  },

  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    localStorage.removeItem('role');
  },

  getCurrentUser: () => {
    try {
      const user = JSON.parse(localStorage.getItem('user'));
      return user?.role === 'admin' ? user : null;
    } catch {
      return null;
    }
  },

  isAuthenticated: () => Boolean(localStorage.getItem('token') && authService.getCurrentUser()),

  getMe: async () => {
    const { data } = await api.get('/auth/me');
    if (!data.success || data.data.user.role !== 'admin') {
      throw new Error('Administrator access required');
    }
    localStorage.setItem('user', JSON.stringify(data.data.user));
    return data;
  },
};
