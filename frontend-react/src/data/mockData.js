export const mockUser = {
  name: 'Marcus Sterling',
  role: 'Institutional Admin',
  initials: 'MS',
};

export const mockBalances = {
  available: '$12,450.00',
  held: '$1,200.00',
};

export const mockMetrics = [
  { id: 'credits', label: 'Total Credits', value: '$45,200' },
  { id: 'withdrawals', label: 'Total Withdrawals', value: '$31,550' },
  { id: 'clients', label: 'Active Clients', value: '128' },
  { id: 'pending', label: 'Pending Actions', value: '4' },
];

export const mockRecentActivity = [
  { id: 1, name: 'Amazon Web Services', category: 'Service Fee Payment', amount: '+$240.00', positive: true },
  { id: 2, name: 'Bank Transfer Out', category: 'Withdrawal to ****4421', amount: '-$1,500.00', positive: false },
  { id: 3, name: 'Global SaaS Ltd', category: 'Annual Subscription', amount: '+$1,200.00', positive: true },
  { id: 4, name: 'Vertex Solutions', category: 'Invoice #INV-2901', amount: '+$89.50', positive: true },
  { id: 5, name: 'Internal Transfer', category: 'Transfer to Savings Vault', amount: '-$500.00', positive: false },
];
