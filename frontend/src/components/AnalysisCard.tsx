import React from 'react';
import RiskBadge from './RiskBadge';
import type { Analysis } from '../types';

interface AnalysisCardProps {
  analysis: Analysis;
  showPatient?: boolean;
  onClick?: () => void;
}

const AnalysisCard: React.FC<AnalysisCardProps> = ({ analysis, showPatient = true, onClick }) => {
  const timeAgo = getTimeAgo(analysis.created_at);

  return (
    <div
      className={`analysis-result risk-${analysis.risk_level.toLowerCase()}`}
      style={{ cursor: onClick ? 'pointer' : 'default' }}
      onClick={onClick}
    >
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span style={{ fontWeight: 600, fontSize: '0.95rem' }}>
            {analysis.drug_name || 'Unknown Drug'}
          </span>
          <RiskBadge level={analysis.risk_level} size="sm" />
        </div>
        <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{timeAgo}</span>
      </div>
      {showPatient && analysis.patient_name && (
        <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '4px' }}>
          Patient: {analysis.patient_name}
        </div>
      )}
      {analysis.recommendations && (
        <div style={{
          fontSize: '0.85rem',
          color: 'var(--text-secondary)',
          lineHeight: 1.5,
          display: '-webkit-box',
          WebkitLineClamp: 2,
          WebkitBoxOrient: 'vertical',
          overflow: 'hidden',
        }}>
          {analysis.recommendations.split('\n')[0]}
        </div>
      )}
    </div>
  );
};

function getTimeAgo(dateStr: string): string {
  const now = new Date();
  const date = new Date(dateStr);
  const diffMs = now.getTime() - date.getTime();
  const diffMins = Math.floor(diffMs / 60000);

  if (diffMins < 1) return 'just now';
  if (diffMins < 60) return `${diffMins}m ago`;
  const diffHours = Math.floor(diffMins / 60);
  if (diffHours < 24) return `${diffHours}h ago`;
  const diffDays = Math.floor(diffHours / 24);
  if (diffDays < 30) return `${diffDays}d ago`;
  return date.toLocaleDateString();
}

export default AnalysisCard;
