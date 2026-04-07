import apiClient from './apiClient';
import type { LoginRequest, TokenResponse } from '../types';

export const authService = {
  async login(data: LoginRequest): Promise<TokenResponse> {
    const response = await apiClient.post<TokenResponse>('/auth/login', data);
    return response.data;
  },

  async register(data: { email: string; password: string; full_name: string }): Promise<any> {
    const response = await apiClient.post('/auth/register', data);
    return response.data;
  },
};
