import React from 'react';

interface RiskBadgeProps {
  level: string;
  size?: 'sm' | 'md';
}

const RiskBadge: React.FC<RiskBadgeProps> = ({ level, size = 'md' }) => {
  const normalizedLevel = level.toUpperCase();

  const classMap: Record<string, string> = {
    LOW: 'badge-low',
    MODERATE: 'badge-moderate',
    HIGH: 'badge-high',
    CONTRAINDICATED: 'badge-contraindicated',
    PENDING: 'badge-pending',
    COMPLETED: 'badge-low',
    FAILED: 'badge-high',
  };

  const labelMap: Record<string, string> = {
    LOW: '● Low Risk',
    MODERATE: '▲ Moderate',
    HIGH: '⚠ High Risk',
    CONTRAINDICATED: '⛔ Contraindicated',
    PENDING: '◌ Pending',
    COMPLETED: '✓ Completed',
    FAILED: '✗ Failed',
  };

  const badgeClass = classMap[normalizedLevel] || 'badge-pending';
  const label = labelMap[normalizedLevel] || normalizedLevel;

  return (
    <span
      className={`badge ${badgeClass}`}
      style={size === 'sm' ? { fontSize: '0.7rem', padding: '2px 8px' } : {}}
    >
      {label}
    </span>
  );
};

export default RiskBadge;
