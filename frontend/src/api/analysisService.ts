import apiClient from './apiClient';
import type {
  Analysis,
  AnalysisListResponse,
  AnalysisRequest,
  DashboardStats,
  QuickCheckRequest,
  QuickCheckResponse,
  MultiDrugAnalysisRequest,
  MultiDrugAnalysisResponse,
} from '../types';

export const analysisService = {
  async run(data: AnalysisRequest): Promise<Analysis> {
    const response = await apiClient.post<Analysis>('/analysis', data);
    return response.data;
  },

  async getById(id: string): Promise<Analysis> {
    const response = await apiClient.get<Analysis>(`/analysis/${id}`);
    return response.data;
  },

  async getByPatient(patientId: string): Promise<AnalysisListResponse> {
    const response = await apiClient.get<AnalysisListResponse>(
      `/analysis/patient/${patientId}`
    );
    return response.data;
  },

  async getRecent(limit = 10): Promise<AnalysisListResponse> {
    const response = await apiClient.get<AnalysisListResponse>('/analysis/recent', {
      params: { limit },
    });
    return response.data;
  },

  async getStats(): Promise<DashboardStats> {
    const response = await apiClient.get<DashboardStats>('/stats');
    return response.data;
  },

  async quickCheck(data: QuickCheckRequest): Promise<QuickCheckResponse> {
    const response = await apiClient.post<QuickCheckResponse>('/analysis/quick-check', data);
    return response.data;
  },

  async multiDrugAnalysis(data: MultiDrugAnalysisRequest): Promise<MultiDrugAnalysisResponse> {
    const response = await apiClient.post<MultiDrugAnalysisResponse>('/analysis/multi', data);
    return response.data;
  },

  async multiDrugQuickCheck(data: { genetic_profile: Record<string, string>; drug_ids: string[] }): Promise<MultiDrugAnalysisResponse> {
    const response = await apiClient.post<MultiDrugAnalysisResponse>('/analysis/multi-check', data);
    return response.data;
  },
};
