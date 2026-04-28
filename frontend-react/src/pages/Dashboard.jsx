import React from 'react';
import Navbar from '../components/Navbar';
import BalanceCard from '../components/BalanceCard';
import StatsCard from '../components/StatsCard';
import RevenueChart from '../components/RevenueChart';
import ActivityList from '../components/ActivityList';
import { AlertIcon } from '../components/icons';
import { mockBalances, mockMetrics, mockRecentActivity } from '../data/mockData';

const Dashboard = () => {
  return (
    <>
      <Navbar title="Overview" />
      <div className="dashboard-grid">
        <BalanceCard available={mockBalances.available} held={mockBalances.held} />

        <div className="card notice-card col-span-4">
          <div className="notice-icon"><AlertIcon /></div>
          <div>
            <div className="notice-title">Risk Review Notice</div>
            <div className="notice-text">
              Funds are temporarily held pending verification of recent high-value transaction #TR-9902.
            </div>
          </div>
        </div>

        {mockMetrics.map(metric => (
          <StatsCard key={metric.id} label={metric.label} value={metric.value} />
        ))}

        <RevenueChart />
        <ActivityList activities={mockRecentActivity} />
      </div>
    </>
  );
};

export default Dashboard;
