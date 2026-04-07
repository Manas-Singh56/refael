import { create } from 'zustand';
import type { User } from '../types';

interface AuthState {
  token: string | null;
  user: User | null;
  isAuthenticated: boolean;
  setAuth: (token: string, user: User) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>((set) => {
  const storedToken = localStorage.getItem('refael_token');
  const storedUser = localStorage.getItem('refael_user');

  return {
    token: storedToken,
    user: storedUser ? JSON.parse(storedUser) : null,
    isAuthenticated: !!storedToken,

    setAuth: (token: string, user: User) => {
      localStorage.setItem('refael_token', token);
      localStorage.setItem('refael_user', JSON.stringify(user));
      set({ token, user, isAuthenticated: true });
    },

    logout: () => {
      localStorage.removeItem('refael_token');
      localStorage.removeItem('refael_user');
      set({ token: null, user: null, isAuthenticated: false });
    },
  };
});
