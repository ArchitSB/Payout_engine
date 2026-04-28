import React from 'react';
import Navbar from '../components/Navbar';

const PayoutHistory = () => {
  return (
    <>
      <Navbar title="Payout History" />
      <div className="card">
        <p style={{ color: 'var(--on-surface-variant)' }}>
          This section is currently under development. Check back later to see your full transaction history and reporting.
        </p>
      </div>
    </>
  );
};

export default PayoutHistory;
