import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import StatsCard from '../components/StatsCard';
import AnalysisCard from '../components/AnalysisCard';
import AddPatientModal from '../components/AddPatientModal';
import { usePatientData } from '../hooks/usePatientData';
import { usePatientStore } from '../state/patientStore';
import { analysisService } from '../api/analysisService';
import type { Analysis, DashboardStats } from '../types';

const DashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [recentAnalyses, setRecentAnalyses] = useState<Analysis[]>([]);
  const [loadingStats, setLoadingStats] = useState(true);

  const { patients, loading: patientsLoading, refetch } = usePatientData();
  const { searchQuery, setSearchQuery } = usePatientStore();
  const [showAddPatient, setShowAddPatient] = useState(false);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const [statsData, analysesData] = await Promise.all([
          analysisService.getStats(),
          analysisService.getRecent(5),
        ]);
        setStats(statsData);
        setRecentAnalyses(analysesData.analyses);
      } catch (err) {
        console.error('Failed to fetch dashboard data:', err);
      } finally {
        setLoadingStats(false);
      }
    };
    fetchDashboardData();
  }, []);

  return (
    <div>
      <div className="page-header">
        <h1>Dashboard</h1>
        <p>Pharmacogenomics overview and patient management</p>
      </div>

      {/* Stats Grid */}
      <div className="stats-grid">
        <StatsCard
          icon="👥"
          label="Total Patients"
          value={stats?.total_patients ?? '—'}
          color="#3b82f6"
        />
        <StatsCard
          icon="🧬"
          label="Analyses Run"
          value={stats?.total_analyses ?? '—'}
          color="#00d4aa"
        />
        <StatsCard
          icon="⚠️"
          label="High Risk Alerts"
          value={stats?.high_risk_count ?? '—'}
          color="#ef4444"
        />
        <StatsCard
          icon="💊"
          label="Drugs Monitored"
          value={stats?.total_drugs ?? '—'}
          color="#f59e0b"
        />
      </div>

      <div className="two-col">
        {/* Patient List */}
        <div>
          <div className="section-header">
            <h2>Patients</h2>
            <button className="btn btn-primary btn-sm" onClick={() => setShowAddPatient(true)}>
              + Add Patient
            </button>
          </div>

          <div className="search-bar">
            <span className="search-icon">🔍</span>
            <input
              type="text"
              className="form-input"
              placeholder="Search patients by name or MRN..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>

          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Name</th>
                  <th>MRN</th>
                  <th>Sex</th>
                  <th>DOB</th>
                  <th>Genes Tested</th>
                </tr>
              </thead>
              <tbody>
                {patientsLoading ? (
                  <tr>
                    <td colSpan={5} style={{ textAlign: 'center', padding: '40px' }}>
                      <span className="spinner" />
                    </td>
                  </tr>
                ) : patients.length === 0 ? (
                  <tr>
                    <td colSpan={5}>
                      <div className="empty-state">
                        <div className="icon">👥</div>
                        <h3>No patients found</h3>
                        <p>Try adjusting your search terms</p>
                      </div>
                    </td>
                  </tr>
                ) : (
                  patients.map((p, idx) => (
                    <tr
                      key={p.id}
                      className="table-row-clickable"
                      onClick={() => navigate(`/patients/${p.id}`)}
                      style={{ animation: `fadeIn 0.3s ease ${idx * 50}ms both` }}
                    >
                      <td>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                          <div style={{
                            width: '36px',
                            height: '36px',
                            borderRadius: '50%',
                            background: 'var(--accent-gradient)',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            fontSize: '0.8rem',
                            fontWeight: 600,
                            color: 'var(--bg-primary)',
                            flexShrink: 0,
                          }}>
                            {p.first_name[0]}{p.last_name[0]}
                          </div>
                          <div>
                            <div style={{ fontWeight: 500 }}>{p.first_name} {p.last_name}</div>
                          </div>
                        </div>
                      </td>
                      <td style={{ fontFamily: 'monospace', color: 'var(--text-secondary)' }}>
                        {p.medical_record_number}
                      </td>
                      <td style={{ color: 'var(--text-secondary)' }}>{p.sex}</td>
                      <td style={{ color: 'var(--text-secondary)' }}>{p.date_of_birth}</td>
                      <td>
                        <span style={{
                          padding: '3px 10px',
                          borderRadius: '12px',
                          fontSize: '0.78rem',
                          fontWeight: 600,
                          background: 'var(--accent-glow)',
                          color: 'var(--accent)',
                        }}>
                          {Object.keys(p.genetic_profile || {}).length} genes
                        </span>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Recent Analyses */}
        <div>
          <div className="section-header">
            <h2>Recent Analyses</h2>
          </div>

          <div className="card" style={{ padding: '20px' }}>
            {loadingStats ? (
              <div style={{ textAlign: 'center', padding: '32px' }}>
                <span className="spinner" />
              </div>
            ) : recentAnalyses.length === 0 ? (
              <div className="empty-state" style={{ padding: '24px' }}>
                <div className="icon">🧬</div>
                <h3>No analyses yet</h3>
                <p>Run your first PGx analysis from a patient's profile</p>
              </div>
            ) : (
              recentAnalyses.map((a, idx) => (
                <div key={a.id} style={{ animation: `fadeIn 0.3s ease ${idx * 80}ms both` }}>
                  <AnalysisCard analysis={a} />
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      {showAddPatient && (
        <AddPatientModal
          onClose={() => setShowAddPatient(false)}
          onCreated={() => refetch()}
        />
      )}
    </div>
  );
};

export default DashboardPage;
