import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { patientService } from '../api/patientService';
import { drugService } from '../api/drugService';
import { analysisService } from '../api/analysisService';
import RiskBadge from '../components/RiskBadge';
import { useToast } from '../components/ToastProvider';
import type {
  Patient,
  Drug,
  QuickCheckResponse,
  MultiDrugAnalysisResponse,
  AffectedGene,
  AlternativeDrug,
  InteractionWarning,
} from '../types';

type TabId = 'patient' | 'quick';

const AnalysisPage: React.FC = () => {
  const navigate = useNavigate();
  const { addToast } = useToast();
  const [tab, setTab] = useState<TabId>('patient');

  // Shared
  const [drugs, setDrugs] = useState<Drug[]>([]);
  const [selectedDrugIds, setSelectedDrugIds] = useState<string[]>([]);
  const [running, setRunning] = useState(false);

  // Patient mode
  const [patients, setPatients] = useState<Patient[]>([]);
  const [selectedPatientId, setSelectedPatientId] = useState('');
  const [multiResult, setMultiResult] = useState<MultiDrugAnalysisResponse | null>(null);

  // Quick-check mode
  const [geneticJson, setGeneticJson] = useState('{\n  "CYP2D6": "*4/*4",\n  "CYP2C19": "*1/*1"\n}');
  const [quickResult, setQuickResult] = useState<QuickCheckResponse | null>(null);

  useEffect(() => {
    const load = async () => {
      try {
        const [pData, dData] = await Promise.all([
          patientService.getAll(0, 100),
          drugService.getAll(0, 100),
        ]);
        setPatients(pData.patients);
        setDrugs(dData.drugs);
      } catch (err) {
        console.error(err);
      }
    };
    load();
  }, []);

  const toggleDrug = (id: string) => {
    setSelectedDrugIds((prev) =>
      prev.includes(id) ? prev.filter((d) => d !== id) : [...prev, id]
    );
  };

  // Patient multi-drug analysis
  const handlePatientAnalysis = async () => {
    if (!selectedPatientId || selectedDrugIds.length === 0) return;
    setRunning(true);
    setMultiResult(null);
    try {
      if (selectedDrugIds.length === 1) {
        // single drug — use the standard analysis endpoint
        const result = await analysisService.run({
          patient_id: selectedPatientId,
          drug_id: selectedDrugIds[0],
        });
        // Convert single result to multi format for uniform display
        const drug = drugs.find((d) => d.id === selectedDrugIds[0]);
        setMultiResult({
          overall_risk: result.risk_level,
          per_drug_results: [
            {
              drug_id: result.drug_id,
              drug_name: drug?.name || result.drug_name || 'Drug',
              risk_level: result.risk_level,
              affected_genes: result.affected_genes || [],
              recommendations: result.recommendations || '',
              alternatives: [],
            },
          ],
          interaction_warnings: [],
          summary: '',
        });
        addToast('success', 'Analysis complete', `Risk: ${result.risk_level}`);
      } else {
        // multi-drug
        const result = await analysisService.multiDrugAnalysis({
          patient_id: selectedPatientId,
          drug_ids: selectedDrugIds,
        });
        setMultiResult(result);
        addToast('success', 'Multi-drug analysis complete', `Overall risk: ${result.overall_risk}`);
      }
    } catch (err: any) {
      addToast('error', 'Analysis failed', err.response?.data?.detail || 'Something went wrong');
    } finally {
      setRunning(false);
    }
  };

  // Quick check
  const handleQuickCheck = async () => {
    if (selectedDrugIds.length !== 1) {
      addToast('info', 'Select one drug', 'Quick-check works with a single drug.');
      return;
    }
    let profile: Record<string, string>;
    try {
      profile = JSON.parse(geneticJson);
    } catch {
      addToast('error', 'Invalid JSON', 'Please enter a valid JSON genetic profile.');
      return;
    }
    setRunning(true);
    setQuickResult(null);
    try {
      const result = await analysisService.quickCheck({
        genetic_profile: profile,
        drug_id: selectedDrugIds[0],
      });
      setQuickResult(result);
      addToast('success', 'Quick check complete', `Risk: ${result.risk_level}`);
    } catch (err: any) {
      addToast('error', 'Quick check failed', err.response?.data?.detail || 'Something went wrong');
    } finally {
      setRunning(false);
    }
  };

  const clearResults = () => {
    setMultiResult(null);
    setQuickResult(null);
    setSelectedDrugIds([]);
  };

  return (
    <div className="fade-in">
      <div className="page-header">
        <h1>PGx Analysis</h1>
        <p>Analyze drug-gene interactions and detect enzyme competition risks</p>
      </div>

      {/* Tabs */}
      <div className="tabs">
        <button className={`tab ${tab === 'patient' ? 'tab-active' : ''}`} onClick={() => { setTab('patient'); clearResults(); }}>
          👤 Patient Analysis
        </button>
        <button className={`tab ${tab === 'quick' ? 'tab-active' : ''}`} onClick={() => { setTab('quick'); clearResults(); }}>
          ⚡ Quick Check
        </button>
      </div>

      {/* Setup */}
      <div className="analysis-setup">
        {/* Left: Patient / Genetic Profile */}
        <div className="card" style={{ padding: '24px' }}>
          {tab === 'patient' ? (
            <>
              <div className="form-group">
                <label className="form-label" htmlFor="analysis-patient">Select Patient</label>
                <select
                  id="analysis-patient"
                  className="form-select"
                  value={selectedPatientId}
                  onChange={(e) => setSelectedPatientId(e.target.value)}
                >
                  <option value="">Choose a patient...</option>
                  {patients.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.first_name} {p.last_name} — {p.medical_record_number}
                    </option>
                  ))}
                </select>
              </div>
              {selectedPatientId && (() => {
                const patient = patients.find((p) => p.id === selectedPatientId);
                if (!patient) return null;
                return (
                  <div style={{ marginTop: '8px' }}>
                    <div style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginBottom: '8px' }}>Genetic Profile:</div>
                    <div className="gene-chips">
                      {Object.entries(patient.genetic_profile || {}).map(([gene, gt]) => (
                        <div key={gene} className="gene-chip">
                          <span style={{ fontFamily: 'monospace', fontWeight: 600 }}>{gene}</span>
                          <span style={{ opacity: 0.7 }}>{gt}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                );
              })()}
            </>
          ) : (
            <div className="form-group" style={{ marginBottom: 0 }}>
              <label className="form-label" htmlFor="genetic-json">Genetic Profile (JSON)</label>
              <textarea
                id="genetic-json"
                className="form-textarea"
                value={geneticJson}
                onChange={(e) => setGeneticJson(e.target.value)}
                rows={7}
              />
              <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '8px' }}>
                Enter gene → genotype pairs. Example: {`{"CYP2D6": "*4/*4"}`}
              </p>
            </div>
          )}
        </div>

        {/* Right: Drug Selection */}
        <div className="card" style={{ padding: '24px' }}>
          <label className="form-label">
            Select Drug{tab === 'patient' ? 's' : ''} ({selectedDrugIds.length} selected)
          </label>
          <div className="multi-select-list">
            {drugs.map((drug) => {
              const isSelected = selectedDrugIds.includes(drug.id);
              return (
                <div
                  key={drug.id}
                  className={`multi-select-item ${isSelected ? 'selected' : ''}`}
                  onClick={() => {
                    if (tab === 'quick') {
                      // single select for quick check
                      setSelectedDrugIds(isSelected ? [] : [drug.id]);
                    } else {
                      toggleDrug(drug.id);
                    }
                  }}
                >
                  <div className="multi-select-checkbox">
                    {isSelected ? '✓' : ''}
                  </div>
                  <div style={{ flex: 1 }}>
                    <div style={{ fontWeight: 500, fontSize: '0.9rem' }}>{drug.name}</div>
                    <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                      {drug.generic_name} • {drug.drug_class}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Run Button */}
      <div style={{ textAlign: 'center', marginBottom: '32px' }}>
        <button
          className="btn btn-primary btn-lg"
          onClick={tab === 'patient' ? handlePatientAnalysis : handleQuickCheck}
          disabled={running || selectedDrugIds.length === 0 || (tab === 'patient' && !selectedPatientId)}
          style={{ minWidth: '260px' }}
        >
          {running ? (
            <>
              <span className="spinner" style={{ width: '18px', height: '18px', borderWidth: '2px' }} />
              Analyzing...
            </>
          ) : (
            <>🧪 Run {tab === 'patient' && selectedDrugIds.length > 1 ? 'Multi-Drug ' : ''}Analysis</>
          )}
        </button>
      </div>

      {/* Results — Patient Mode */}
      {multiResult && (
        <div className="result-section fade-in">
          <div className="flex-between" style={{ marginBottom: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <h2 style={{ fontSize: '1.2rem', fontWeight: 700 }}>Analysis Results</h2>
              <RiskBadge level={multiResult.overall_risk} />
            </div>
          </div>

          {/* Interaction Warnings */}
          {multiResult.interaction_warnings.length > 0 && (
            <div style={{ marginBottom: '24px' }}>
              <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '12px', color: 'var(--risk-moderate)' }}>
                ⚠️ Interaction Warnings
              </h3>
              {multiResult.interaction_warnings.map((w: InteractionWarning, i: number) => (
                <div key={i} className={`warning-card severity-${w.severity.toLowerCase()}`}>
                  <div className="warning-title">
                    <RiskBadge level={w.severity} size="sm" />
                    <span>Enzyme Competition: {w.genes_involved.join(', ')}</span>
                  </div>
                  <div className="warning-detail">{w.warning}</div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '6px' }}>
                    Drugs involved: {w.drugs_involved.join(', ')}
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Per-Drug Results */}
          {multiResult.per_drug_results.map((dr, idx) => (
            <div key={dr.drug_id} className="card" style={{ marginBottom: '16px', padding: '20px', animation: `fadeIn 0.3s ease ${idx * 80}ms both` }}>
              <div className="flex-between" style={{ marginBottom: '16px' }}>
                <div>
                  <span style={{ fontWeight: 600, fontSize: '1rem' }}>{dr.drug_name}</span>
                </div>
                <RiskBadge level={dr.risk_level} />
              </div>

              {dr.affected_genes?.map((g: AffectedGene, i: number) => (
                <div key={i} style={{
                  padding: '10px 14px',
                  marginBottom: '8px',
                  borderRadius: 'var(--radius-sm)',
                  background: 'rgba(0,0,0,0.2)',
                  border: '1px solid rgba(255,255,255,0.03)',
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                    <span style={{ fontFamily: 'monospace', fontWeight: 600, color: 'var(--accent)' }}>{g.gene}</span>
                    <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{g.genotype} • {g.phenotype}</span>
                    <RiskBadge level={g.risk_level} size="sm" />
                  </div>
                  <p style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', lineHeight: 1.5, margin: 0 }}>
                    {g.recommendation}
                  </p>
                </div>
              ))}

              {/* Alternatives */}
              {(dr as any).alternatives?.length > 0 && (
                <div style={{ marginTop: '12px' }}>
                  <div style={{ fontSize: '0.82rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '8px' }}>
                    💡 Safer Alternatives:
                  </div>
                  {(dr as any).alternatives.map((alt: AlternativeDrug) => (
                    <div key={alt.drug_id} style={{
                      display: 'flex', alignItems: 'center', gap: '10px',
                      padding: '8px 12px', borderRadius: 'var(--radius-sm)',
                      background: 'rgba(16,185,129,0.05)', marginBottom: '4px',
                    }}>
                      <span style={{ fontWeight: 500, fontSize: '0.88rem' }}>{alt.drug_name}</span>
                      <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>({alt.generic_name})</span>
                      <RiskBadge level={alt.risk_level} size="sm" />
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Results — Quick Check */}
      {quickResult && (
        <div className="result-section fade-in">
          <div className="flex-between" style={{ marginBottom: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <h2 style={{ fontSize: '1.2rem', fontWeight: 700 }}>Quick Check: {quickResult.drug_name}</h2>
              <RiskBadge level={quickResult.risk_level} />
            </div>
          </div>

          <div className="card" style={{ padding: '20px', marginBottom: '16px' }}>
            {quickResult.affected_genes.map((g: AffectedGene, i: number) => (
              <div key={i} style={{
                padding: '10px 14px',
                marginBottom: '8px',
                borderRadius: 'var(--radius-sm)',
                background: 'rgba(0,0,0,0.2)',
                border: '1px solid rgba(255,255,255,0.03)',
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                  <span style={{ fontFamily: 'monospace', fontWeight: 600, color: 'var(--accent)' }}>{g.gene}</span>
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{g.genotype} • {g.phenotype}</span>
                  <RiskBadge level={g.risk_level} size="sm" />
                </div>
                <p style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', lineHeight: 1.5, margin: 0 }}>
                  {g.recommendation}
                </p>
              </div>
            ))}
          </div>

          {quickResult.alternatives.length > 0 && (
            <div className="card" style={{ padding: '20px' }}>
              <div style={{ fontSize: '0.92rem', fontWeight: 600, marginBottom: '12px' }}>
                💡 Safer Alternatives in Class
              </div>
              {quickResult.alternatives.map((alt: AlternativeDrug) => (
                <div key={alt.drug_id} style={{
                  display: 'flex', alignItems: 'center', gap: '10px',
                  padding: '10px 12px', borderRadius: 'var(--radius-sm)',
                  background: 'rgba(16,185,129,0.05)', marginBottom: '6px',
                }}>
                  <span style={{ fontWeight: 500 }}>{alt.drug_name}</span>
                  <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>({alt.generic_name}) • {alt.drug_class}</span>
                  <div style={{ marginLeft: 'auto' }}><RiskBadge level={alt.risk_level} size="sm" /></div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default AnalysisPage;
