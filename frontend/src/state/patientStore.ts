import { create } from 'zustand';
import type { Patient } from '../types';

interface PatientState {
  patients: Patient[];
  total: number;
  loading: boolean;
  error: string | null;
  searchQuery: string;
  setPatients: (patients: Patient[], total: number) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  setSearchQuery: (query: string) => void;
}

export const usePatientStore = create<PatientState>((set) => ({
  patients: [],
  total: 0,
  loading: false,
  error: null,
  searchQuery: '',

  setPatients: (patients, total) => set({ patients, total, error: null }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error, loading: false }),
  setSearchQuery: (searchQuery) => set({ searchQuery }),
}));
