// services/api.js

const BASE_URL = '/api'; // Adjust when connecting to Django

export const fetchDashboardData = async () => {
  // Placeholder for future GET /dashboard
  // const response = await fetch(`${BASE_URL}/dashboard`);
  // return response.json();
  console.log('Fetching dashboard data...');
  return Promise.resolve({});
};

export const createPayout = async (payload) => {
  // Placeholder for future POST /payouts
  // const response = await fetch(`${BASE_URL}/payouts`, {
  //   method: 'POST',
  //   headers: { 'Content-Type': 'application/json' },
  //   body: JSON.stringify(payload),
  // });
  // return response.json();
  console.log('Creating payout...', payload);
  return Promise.resolve({ success: true });
};

export const fetchPayoutHistory = async () => {
  // Placeholder for future GET /payout-history
  // const response = await fetch(`${BASE_URL}/payout-history`);
  // return response.json();
  console.log('Fetching payout history...');
  return Promise.resolve([]);
};
