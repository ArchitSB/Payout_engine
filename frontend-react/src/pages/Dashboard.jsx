import { useCallback, useEffect, useMemo, useState } from "react";
import Navbar from "../components/Navbar";
import BalanceCard from "../components/BalanceCard";
import ActivityList from "../components/ActivityList";
import { AlertIcon } from "../components/icons";
import { DEFAULT_MERCHANT_ID } from "../config/api";
import { getDashboard } from "../services/api";

const Dashboard = () => {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchDashboard = useCallback(async () => {
    try {
      setError("");
      const data = await getDashboard(DEFAULT_MERCHANT_ID);
      setDashboard(data);
    } catch (err) {
      setError(err.message || "Failed to load dashboard.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDashboard();
    const interval = setInterval(fetchDashboard, 3000);
    return () => clearInterval(interval);
  }, [fetchDashboard]);

  const formatPaise = (paise) =>
    `Rs. ${(Number(paise || 0) / 100).toLocaleString("en-IN", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })}`;

  const activities = useMemo(
    () =>
      (dashboard?.recent_ledger || []).map((entry) => {
        const positiveTypes = ["credit", "release"];
        const positive = positiveTypes.includes(entry.type);
        const signed = `${positive ? "+" : "-"}${formatPaise(entry.amount_paise)}`;
        return {
          id: entry.id,
          name: entry.type.toUpperCase(),
          category: entry.reference_id,
          positive,
          amount: signed,
        };
      }),
    [dashboard],
  );

  return (
    <>
      <Navbar title="Overview" />
      <div className="dashboard-grid">
        <BalanceCard
          available={formatPaise(dashboard?.available_balance)}
          held={formatPaise(dashboard?.held_balance)}
        />

        <div className="card notice-card col-span-4">
          <div className="notice-icon"><AlertIcon /></div>
          <div>
            <div className="notice-title">Live Ledger Status</div>
            <div className="notice-text">
              {error
                ? error
                : loading
                  ? "Loading dashboard..."
                  : "Auto-refresh is active every 3 seconds."}
            </div>
          </div>
        </div>

        <div className="card col-span-8">
          <div className="section-title" style={{ marginTop: 0 }}>Recent Payouts</div>
          <div className="activity-list">
            {(dashboard?.recent_payouts || []).map((payout) => (
              <div className="activity-item" key={payout.id}>
                <div className="activity-details">
                  <span className="activity-name">Payout #{payout.id}</span>
                  <span className="activity-category">
                    Bank Account ID: {payout.bank_account_id}
                  </span>
                </div>
                <div style={{ textAlign: "right" }}>
                  <div className="activity-name">{formatPaise(payout.amount_paise)}</div>
                  <div className="activity-category">{payout.status}</div>
                </div>
              </div>
            ))}
            {!loading && (dashboard?.recent_payouts || []).length === 0 && (
              <div className="activity-category">No payouts found.</div>
            )}
          </div>
        </div>

        <ActivityList activities={activities} />
      </div>
    </>
  );
};

export default Dashboard;
