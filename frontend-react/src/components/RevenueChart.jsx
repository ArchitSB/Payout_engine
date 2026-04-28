import React from 'react';

const RevenueChart = () => {
  return (
    <div className="col-span-8">
      <h2 className="section-title">Revenue Flow</h2>
      <div className="card">
        <div style={{ marginBottom: 'var(--spacing-sm)', color: 'var(--on-surface-variant)' }}>
          30-day USD inflow performance
        </div>
        <div className="chart-placeholder">
          [Chart Component Rendering]
        </div>
      </div>
    </div>
  );
};

export default RevenueChart;
