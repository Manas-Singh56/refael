import React from 'react';
import type { GeneticSummaryItem } from '../types';

interface GeneCardProps {
  item: GeneticSummaryItem;
}

const phenotypeColor = (phenotype: string): string => {
  const p = phenotype.toLowerCase();
  if (p.includes('poor')) return 'var(--risk-high)';
  if (p.includes('intermediate')) return 'var(--risk-moderate)';
  if (p.includes('ultra') || p.includes('rapid')) return 'var(--risk-contra)';
  if (p.includes('normal')) return 'var(--risk-low)';
  return 'var(--text-muted)';
};

const phenotypeBg = (phenotype: string): string => {
  const p = phenotype.toLowerCase();
  if (p.includes('poor')) return 'var(--risk-high-bg)';
  if (p.includes('intermediate')) return 'var(--risk-moderate-bg)';
  if (p.includes('ultra') || p.includes('rapid')) return 'var(--risk-contra-bg)';
  if (p.includes('normal')) return 'var(--risk-low-bg)';
  return 'rgba(100,116,139,0.1)';
};

const GeneCard: React.FC<GeneCardProps> = ({ item }) => (
  <div className="card" style={{ padding: '20px' }}>
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
      <div style={{
        fontSize: '1rem',
        fontWeight: 700,
        fontFamily: 'monospace',
        color: 'var(--accent)',
        letterSpacing: '0.02em',
      }}>
        {item.gene}
      </div>
      <div style={{
        padding: '3px 10px',
        borderRadius: '12px',
        fontSize: '0.75rem',
        fontWeight: 600,
        fontFamily: 'monospace',
        background: 'rgba(255,255,255,0.05)',
        color: 'var(--text-secondary)',
      }}>
        {item.genotype}
      </div>
    </div>
    <div style={{
      display: 'inline-block',
      padding: '4px 12px',
      borderRadius: '8px',
      fontSize: '0.78rem',
      fontWeight: 600,
      background: phenotypeBg(item.phenotype),
      color: phenotypeColor(item.phenotype),
      marginBottom: '10px',
    }}>
      {item.phenotype}
    </div>
    <p style={{
      fontSize: '0.82rem',
      color: 'var(--text-secondary)',
      lineHeight: 1.5,
    }}>
      {item.description}
    </p>
  </div>
);

export default GeneCard;
