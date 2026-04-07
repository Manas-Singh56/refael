import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { patientService } from '../api/patientService';
import { drugService } from '../api/drugService';
import { analysisService } from '../api/analysisService';
import GeneCard from '../components/GeneCard';
import RiskBadge from '../components/RiskBadge';
import AnalysisCard from '../components/AnalysisCard';
import type { PatientDetail, Drug, Analysis } from '../types';

const PatientDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [patient, setPatient] = useState<PatientDetail | null>(null);
  const [analyses, setAnalyses] = useState<Analysis[]>([]);
  const [drugs, setDrugs] = useState<Drug[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Analysis modal state
  const [showAnalysisModal, setShowAnalysisModal] = useState(false);
  const [selectedDrugId, setSelectedDrugId] = useState('');
  const [runningAnalysis, setRunningAnalysis] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<Analysis | null>(null);

  useEffect(() => {
    if (!id) return;
    const fetchData = async () => {
      setLoading(true);
      try {
        const [patientData, analysesData, drugsData] = await Promise.all([
          patientService.getById(id),
          analysisService.getByPatient(id),
          drugService.getAll(0, 50),
        ]);
        setPatient(patientData);
        setAnalyses(analysesData.analyses);
        setDrugs(drugsData.drugs);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load patient data');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id]);

  const handleRunAnalysis = async () => {
    if (!selectedDrugId || !id) return;
    setRunningAnalysis(true);
    setAnalysisResult(null);
    try {
      const result = await analysisService.run({
        patient_id: id,
        drug_id: selectedDrugId,
      });
      setAnalysisResult(result);
      setAnalyses((prev) => [result, ...prev]);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Analysis failed');
    } finally {
      setRunningAnalysis(false);
    }
  };

  if (loading) {
    return (
      <div className="loading-page">
        <span className="spinner" />
        <p style={{ color: 'var(--text-muted)' }}>Loading patient data...</p>
      </div>
    );
  }

  if (error && !patient) {
    return (
      <div className="loading-page">
        <div className="alert alert-error">{error}</div>
        <button className="btn btn-secondary" onClick={() => navigate('/dashboard')}>
          Back to Dashboard
        </button>
      </div>
    );
  }

  if (!patient) return null;

  const initials = `${patient.first_name[0]}${patient.last_name[0]}`;

  return (
    <div className="fade-in">
      {/* Breadcrumb */}
      <div style={{ marginBottom: '20px', fontSize: '0.85rem' }}>
        <span
          onClick={() => navigate('/dashboard')}
          style={{ color: 'var(--text-muted)', cursor: 'pointer' }}
        >
          Dashboard
        </span>
        <span style={{ color: 'var(--text-muted)', margin: '0 8px' }}>/</span>
        <span style={{ color: 'var(--text-secondary)' }}>
          {patient.first_name} {patient.last_name}
        </span>
      </div>

      {/* Patient Header */}
      <div className="card" style={{ marginBottom: '24px' }}>
        <div className="patient-header" style={{ marginBottom: 0 }}>
          <div className="patient-avatar">{initials}</div>
          <div className="patient-info" style={{ flex: 1 }}>
            <h1>{patient.first_name} {patient.last_name}</h1>
            <div className="patient-meta">
              <span>🆔 {patient.medical_record_number}</span>
              <span>📅 {patient.date_of_birth}</span>
              <span>⚧ {patient.sex}</span>
              <span>🧬 {patient.genetic_summary.length} genes profiled</span>
              <span>📋 {patient.analysis_count} analyses</span>
            </div>
          </div>
          <button
            className="btn btn-primary"
            onClick={() => {
              setShowAnalysisModal(true);
              setAnalysisResult(null);
              setSelectedDrugId('');
            }}
          >
            🧪 Run Analysis
          </button>
        </div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {/* Genetic Profile */}
      <div style={{ marginBottom: '32px' }}>
        <div className="section-header">
          <h2>Genetic Profile</h2>
        </div>
        <div className="gene-grid">
          {patient.genetic_summary.map((item, idx) => (
            <div key={item.gene} style={{ animation: `fadeIn 0.3s ease ${idx * 80}ms both` }}>
              <GeneCard item={item} />
            </div>
          ))}
        </div>
      </div>

      {/* Analysis History */}
      <div>
        <div className="section-header">
          <h2>Analysis History</h2>
          <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
            {analyses.length} total
          </span>
        </div>

        {analyses.length === 0 ? (
          <div className="card">
            <div className="empty-state">
              <div className="icon">🧪</div>
              <h3>No analyses yet</h3>
              <p>Run a PGx analysis to see drug interaction results</p>
            </div>
          </div>
        ) : (
          <div className="card" style={{ padding: '20px' }}>
            {analyses.map((a, idx) => (
              <div key={a.id} style={{ animation: `fadeIn 0.3s ease ${idx * 60}ms both` }}>
                <AnalysisCard analysis={a} showPatient={false} />
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Analysis Modal */}
      {showAnalysisModal && (
        <div className="modal-overlay" onClick={() => !runningAnalysis && setShowAnalysisModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h2>🧪 Run PGx Analysis</h2>
            <p style={{ color: 'var(--text-secondary)', marginBottom: '20px', fontSize: '0.9rem' }}>
              Select a drug to analyze against {patient.first_name}'s genetic profile.
            </p>

            <div className="form-group">
              <label className="form-label" htmlFor="drug-select">Select Drug</label>
              <select
                id="drug-select"
                className="form-select"
                value={selectedDrugId}
                onChange={(e) => setSelectedDrugId(e.target.value)}
              >
                <option value="">Choose a drug...</option>
                {drugs.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name} ({d.generic_name}) — {d.drug_class}
                  </option>
                ))}
              </select>
            </div>

            {analysisResult && (
              <div style={{
                margin: '20px 0',
                padding: '16px',
                borderRadius: 'var(--radius-md)',
                background: 'rgba(0,0,0,0.3)',
                border: '1px solid var(--glass-border)',
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '12px' }}>
                  <span style={{ fontWeight: 600 }}>Result:</span>
                  <RiskBadge level={analysisResult.risk_level} />
                </div>

                {analysisResult.affected_genes?.map((g, i) => (
                  <div key={i} style={{
                    padding: '10px',
                    marginBottom: '8px',
                    borderRadius: 'var(--radius-sm)',
                    background: 'rgba(255,255,255,0.02)',
                    border: '1px solid rgba(255,255,255,0.04)',
                  }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                      <span style={{ fontFamily: 'monospace', fontWeight: 600, color: 'var(--accent)' }}>
                        {g.gene}
                      </span>
                      <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                        {g.genotype} • {g.phenotype}
                      </span>
                      <RiskBadge level={g.risk_level} size="sm" />
                    </div>
                    <p style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                      {g.recommendation}
                    </p>
                  </div>
                ))}
              </div>
            )}

            <div style={{ display: 'flex', gap: '12px', marginTop: '16px' }}>
              <button
                className="btn btn-secondary"
                onClick={() => setShowAnalysisModal(false)}
                disabled={runningAnalysis}
              >
                {analysisResult ? 'Close' : 'Cancel'}
              </button>
              {!analysisResult && (
                <button
                  className="btn btn-primary"
                  onClick={handleRunAnalysis}
                  disabled={!selectedDrugId || runningAnalysis}
                  style={{ flex: 1 }}
                >
                  {runningAnalysis ? (
                    <>
                      <span className="spinner" style={{ width: '16px', height: '16px', borderWidth: '2px' }} />
                      Analyzing...
                    </>
                  ) : 'Run Analysis'}
                </button>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default PatientDetailPage;
