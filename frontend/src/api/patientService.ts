import apiClient from './apiClient';
import type { PatientListResponse, PatientDetail, Patient } from '../types';

export const patientService = {
  async getAll(skip = 0, limit = 50, search?: string): Promise<PatientListResponse> {
    const params: Record<string, any> = { skip, limit };
    if (search) params.search = search;
    const response = await apiClient.get<PatientListResponse>('/patients', { params });
    return response.data;
  },

  async getById(id: string): Promise<PatientDetail> {
    const response = await apiClient.get<PatientDetail>(`/patients/${id}`);
    return response.data;
  },

  async create(data: Partial<Patient>): Promise<Patient> {
    const response = await apiClient.post<Patient>('/patients', data);
    return response.data;
  },

  async update(id: string, data: Partial<Patient>): Promise<Patient> {
    const response = await apiClient.put<Patient>(`/patients/${id}`, data);
    return response.data;
  },

  async delete(id: string): Promise<void> {
    await apiClient.delete(`/patients/${id}`);
  },
};
