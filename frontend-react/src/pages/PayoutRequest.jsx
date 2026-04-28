import React from 'react';
import Navbar from '../components/Navbar';

const PayoutRequest = () => {
  return (
    <>
      <Navbar title="Payout Request" />
      <div className="card">
        <p style={{ color: 'var(--on-surface-variant)' }}>
          This section is currently under development. Here you will be able to request payouts to your registered bank accounts.
        </p>
      </div>
    </>
  );
};

export default PayoutRequest;
