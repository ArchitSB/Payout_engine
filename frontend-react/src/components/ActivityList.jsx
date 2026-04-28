import React from 'react';
import { NavLink } from 'react-router-dom';
import { PaymentIcon, HistoryIcon } from './icons';

const ActivityList = ({ activities }) => {
  return (
    <div className="col-span-4">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 className="section-title">Recent Activity</h2>
        <NavLink to="/history" style={{ color: 'var(--primary-container)', fontWeight: '600', textDecoration: 'none', fontSize: '14px' }}>
          View All
        </NavLink>
      </div>
      <div className="card">
        <div className="activity-list">
          {activities.map((activity) => (
            <div className="activity-item" key={activity.id}>
              <div className="activity-info">
                <div className="activity-icon">
                  {activity.positive ? <PaymentIcon /> : <HistoryIcon />}
                </div>
                <div className="activity-details">
                  <span className="activity-name">{activity.name}</span>
                  <span className="activity-category">{activity.category}</span>
                </div>
              </div>
              <div className={`activity-amount ${activity.positive ? 'amount-positive' : 'amount-negative'}`}>
                {activity.amount}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default ActivityList;
