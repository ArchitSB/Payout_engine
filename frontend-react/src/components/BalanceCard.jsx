import React from 'react';

const BalanceCard = ({ available, held }) => {
  return (
    <div className="card col-span-8 balance-card">
      <div className="balance-label">Available Balance</div>
      <div className="balance-amount">{available}</div>
      <div style={{ marginTop: 'var(--spacing-md)' }}>
        <span className="balance-label">Held Balance: </span>
        <span className="held-balance">{held}</span>
      </div>
    </div>
  );
};

export default BalanceCard;
