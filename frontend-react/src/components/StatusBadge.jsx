import React from 'react';

const StatusBadge = ({ status }) => {
  const isPositive = status === 'success' || status === 'completed';
  const badgeStyle = {
    padding: '4px 8px',
    borderRadius: 'var(--radius-sm)',
    fontSize: '12px',
    fontWeight: '600',
    backgroundColor: isPositive ? 'var(--tertiary-container)' : 'var(--surface-container-highest)',
    color: isPositive ? 'var(--on-tertiary-container)' : 'var(--on-surface-variant)',
    textTransform: 'capitalize'
  };

  return <span style={badgeStyle}>{status}</span>;
};

export default StatusBadge;
