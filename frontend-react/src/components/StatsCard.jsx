import React from 'react';

const StatsCard = ({ label, value }) => {
  return (
    <div className="card metric-card col-span-3">
      <div className="balance-label">{label}</div>
      <div className="metric-value">{value}</div>
    </div>
  );
};

export default StatsCard;
