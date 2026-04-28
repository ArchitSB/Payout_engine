import React from 'react';
import Navbar from '../components/Navbar';

const Settings = () => {
  return (
    <>
      <Navbar title="Settings" />
      <div className="card">
        <p style={{ color: 'var(--on-surface-variant)' }}>
          This section is currently under development. Adjust your institutional settings, users, and security preferences here.
        </p>
      </div>
    </>
  );
};

export default Settings;
