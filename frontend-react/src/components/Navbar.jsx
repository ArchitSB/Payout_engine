import React from 'react';
import { mockUser } from '../data/mockData';

const Navbar = ({ title }) => {
  return (
    <header className="header">
      <h1>{title}</h1>
      <div className="user-profile">
        <div className="user-info">
          <div className="user-name">{mockUser.name}</div>
          <div className="user-role">{mockUser.role}</div>
        </div>
        <div className="avatar">{mockUser.initials}</div>
      </div>
    </header>
  );
};

export default Navbar;
