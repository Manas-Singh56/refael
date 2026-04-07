import { useEffect, useCallback } from 'react';
import { patientService } from '../api/patientService';
import { usePatientStore } from '../state/patientStore';

export function usePatientData() {
  const { patients, total, loading, error, searchQuery, setPatients, setLoading, setError } =
    usePatientStore();

  const fetchPatients = useCallback(async (search?: string) => {
    setLoading(true);
    try {
      const data = await patientService.getAll(0, 50, search);
      setPatients(data.patients, data.total);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch patients');
    } finally {
      setLoading(false);
    }
  }, [setPatients, setLoading, setError]);

  useEffect(() => {
    fetchPatients(searchQuery || undefined);
  }, [searchQuery, fetchPatients]);

  return { patients, total, loading, error, refetch: fetchPatients };
}
