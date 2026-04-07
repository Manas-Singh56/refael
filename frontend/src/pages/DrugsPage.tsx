import React, { useEffect, useState } from 'react';
import { drugService } from '../api/drugService';
import RiskBadge from '../components/RiskBadge';
import type { Drug } from '../types';

const DrugsPage: React.FC = () => {
  const [drugs, setDrugs] = useState<Drug[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [expandedId, setExpandedId] = useState<string | null>(null);

  useEffect(() => {
    const fetch = async () => {
      setLoading(true);
      try {
        const data = await drugService.getAll(0, 100, search || undefined);
        setDrugs(data.drugs);
      } catch (err) {
        console.error('Failed to load drugs', err);
      } finally {
        setLoading(false);
      }
    };
    const timer = setTimeout(fetch, search ? 300 : 0);
    return () => clearTimeout(timer);
  }, [search]);

  const toggleExpand = (id: string) => {
    setExpandedId((prev) => (prev === id ? null : id));
  };

  return (
    <div className="fade-in">
      <div className="page-header">
        <h1>Drug Catalog</h1>
        <p>Browse drugs and their pharmacogenomic interaction profiles</p>
      </div>

      <div className="search-bar">
        <span className="search-icon">🔍</span>
        <input
          type="text"
          className="form-input"
          placeholder="Search drugs by name, class, or generic name..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      {loading ? (
        <div className="loading-page" style={{ minHeight: '40vh' }}>
          <span className="spinner" />
        </div>
      ) : drugs.length === 0 ? (
        <div className="card">
          <div className="empty-state">
            <div className="icon">💊</div>
            <h3>No drugs found</h3>
            <p>Try adjusting your search terms</p>
          </div>
        </div>
      ) : (
        <div className="drug-grid">
          {drugs.map((drug, idx) => (
            <div
              key={drug.id}
              className="card drug-card"
              style={{ animation: `fadeIn 0.3s ease ${idx * 60}ms both`, cursor: 'pointer' }}
              onClick={() => toggleExpand(drug.id)}
            >
              <div className="drug-card-header">
                <div>
                  <div className="drug-card-title">{drug.name}</div>
                  <div className="drug-card-generic">{drug.generic_name}</div>
                </div>
                <div className="drug-card-class">{drug.drug_class}</div>
              </div>

              <div className="drug-card-desc">{drug.description}</div>

              {/* PGx Interaction Summary */}
              <div className="drug-interactions-list">
                {Object.entries(drug.pgx_info || {}).map(([gene, phenotypeMap]) => {
                  const riskLevels = Object.values(phenotypeMap).map((v) => v.risk_level);
                  const maxRisk = getMaxRisk(riskLevels);

                  return (
                    <div key={gene} className="drug-interaction-row">
                      <span className="drug-interaction-gene">{gene}</span>
                      <div className="drug-interaction-phenotypes">
                        <RiskBadge level={maxRisk} size="sm" />
                      </div>
                    </div>
                  );
                })}
                {Object.keys(drug.pgx_info || {}).length === 0 && (
                  <div style={{ fontSize: '0.82rem', color: 'var(--text-muted)', padding: '8px 0' }}>
                    No PGx interactions catalogued
                  </div>
                )}
              </div>

              {/* Expanded Detail */}
              {expandedId === drug.id && (
                <div style={{ marginTop: '16px', paddingTop: '16px', borderTop: '1px solid var(--glass-border)' }}>
                  {Object.entries(drug.pgx_info || {}).map(([gene, phenotypeMap]) => (
                    <div key={gene} style={{ marginBottom: '16px' }}>
                      <div style={{
                        fontFamily: 'monospace',
                        fontWeight: 700,
                        color: 'var(--accent)',
                        marginBottom: '8px',
                        fontSize: '0.9rem',
                      }}>
                        {gene} Interactions
                      </div>
                      {Object.entries(phenotypeMap).map(([phenotype, action]) => (
                        <div key={phenotype} style={{
                          padding: '10px 14px',
                          marginBottom: '6px',
                          borderRadius: 'var(--radius-sm)',
                          background: 'rgba(0,0,0,0.2)',
                          border: '1px solid rgba(255,255,255,0.03)',
                        }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                            <span style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', textTransform: 'capitalize' }}>
                              {phenotype.replace(/_/g, ' ')}
                            </span>
                            <RiskBadge level={action.risk_level} size="sm" />
                          </div>
                          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: 1.5, margin: 0 }}>
                            {action.recommendation}
                          </p>
                        </div>
                      ))}
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

const RISK_PRIORITY: Record<string, number> = { LOW: 0, MODERATE: 1, HIGH: 2, CONTRAINDICATED: 3 };

function getMaxRisk(levels: string[]): string {
  let max = 'LOW';
  for (const l of levels) {
    if ((RISK_PRIORITY[l] ?? 0) > (RISK_PRIORITY[max] ?? 0)) max = l;
  }
  return max;
}

export default DrugsPage;
