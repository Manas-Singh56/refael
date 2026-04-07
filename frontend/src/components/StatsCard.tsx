import React from 'react';

interface StatsCardProps {
  icon: string;
  label: string;
  value: number | string;
  color?: string;
  subtitle?: string;
}

const StatsCard: React.FC<StatsCardProps> = ({ icon, label, value, color, subtitle }) => (
  <div className="card" style={{ position: 'relative', overflow: 'hidden' }}>
    <div style={{
      position: 'absolute',
      top: '-20px',
      right: '-20px',
      width: '80px',
      height: '80px',
      borderRadius: '50%',
      background: color ? `${color}10` : 'var(--accent-glow)',
      opacity: 0.5,
    }} />
    <div style={{ display: 'flex', alignItems: 'flex-start', gap: '16px', position: 'relative' }}>
      <div style={{
        width: '48px',
        height: '48px',
        borderRadius: 'var(--radius-md)',
        background: color ? `${color}15` : 'var(--accent-glow)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontSize: '1.4rem',
        flexShrink: 0,
      }}>
        {icon}
      </div>
      <div>
        <div style={{
          fontSize: '0.8rem',
          color: 'var(--text-muted)',
          fontWeight: 500,
          textTransform: 'uppercase',
          letterSpacing: '0.04em',
          marginBottom: '4px',
        }}>
          {label}
        </div>
        <div style={{
          fontSize: '1.75rem',
          fontWeight: 700,
          letterSpacing: '-0.02em',
          color: color || 'var(--text-primary)',
        }}>
          {value}
        </div>
        {subtitle && (
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '2px' }}>
            {subtitle}
          </div>
        )}
      </div>
    </div>
  </div>
);

export default StatsCard;
