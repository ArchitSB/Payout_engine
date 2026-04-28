import React from 'react';
import Navbar from '../components/Navbar';

const Support = () => {
  return (
    <>
      <Navbar title="Support" />
      <div className="card">
        <p style={{ color: 'var(--on-surface-variant)' }}>
          This section is currently under development. Contact our 24/7 institutional support team here.
        </p>
      </div>
    </>
  );
};

export default Support;
