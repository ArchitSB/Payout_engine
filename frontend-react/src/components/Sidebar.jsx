import React from 'react';
import { NavLink } from 'react-router-dom';
import { DashboardIcon, PaymentIcon, HistoryIcon, SettingsIcon, SupportIcon } from './icons';

const Sidebar = () => {
  const navItems = [
    { id: 'dashboard', path: '/', label: 'Dashboard', icon: <DashboardIcon /> },
    { id: 'payments', path: '/payout-request', label: 'Payout Request', icon: <PaymentIcon /> },
    { id: 'history', path: '/history', label: 'Payout History', icon: <HistoryIcon /> },
    { id: 'settings', path: '/settings', label: 'Settings', icon: <SettingsIcon /> },
    { id: 'support', path: '/support', label: 'Support', icon: <SupportIcon /> },
  ];

  return (
    <aside className="sidebar">
      <div className="logo">
        <div className="logo-icon">P</div>
        Playto Pay
      </div>
      <ul className="nav-menu">
        {navItems.map((item) => (
          <li key={item.id} className="nav-item">
            <NavLink 
              to={item.path} 
              className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
            >
              {item.icon}
              {item.label}
            </NavLink>
          </li>
        ))}
      </ul>
      <div style={{ marginTop: 'auto', fontSize: '12px', color: 'var(--on-surface-variant)', textAlign: 'center' }}>
        System Status: Operational
      </div>
    </aside>
  );
};

export default Sidebar;
