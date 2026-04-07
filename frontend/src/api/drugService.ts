import apiClient from './apiClient';
import type { DrugListResponse, Drug } from '../types';

export const drugService = {
  async getAll(skip = 0, limit = 50, search?: string): Promise<DrugListResponse> {
    const params: Record<string, any> = { skip, limit };
    if (search) params.search = search;
    const response = await apiClient.get<DrugListResponse>('/drugs', { params });
    return response.data;
  },

  async getById(id: string): Promise<Drug> {
    const response = await apiClient.get<Drug>(`/drugs/${id}`);
    return response.data;
  },
};
