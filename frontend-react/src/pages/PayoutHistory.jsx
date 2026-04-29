import { useEffect, useState } from "react";
import Navbar from "../components/Navbar";
import { DEFAULT_MERCHANT_ID } from "../config/api";
import { getPayoutHistory } from "../services/api";

const PayoutHistory = () => {
  const [merchantId, setMerchantId] = useState(DEFAULT_MERCHANT_ID);
  const [payouts, setPayouts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadHistory() {
      try {
        setError("");
        setLoading(true);
        const response = await getPayoutHistory(Number(merchantId));
        setPayouts(response?.payouts || []);
      } catch (err) {
        setError(err.message || "Failed to load payout history.");
      } finally {
        setLoading(false);
      }
    }

    loadHistory();
  }, [merchantId]);

  const formatPaise = (paise) =>
    `Rs. ${(Number(paise || 0) / 100).toLocaleString("en-IN", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })}`;

  return (
    <>
      <Navbar title="Payout History" />
      <div className="card">
        <div className="history-header">
          <label>
            Merchant ID
            <input
              type="number"
              min="1"
              value={merchantId}
              onChange={(event) => setMerchantId(event.target.value)}
            />
          </label>
        </div>

        {loading && <p className="form-message">Loading history...</p>}
        {error && <p className="form-message error">{error}</p>}

        {!loading && !error && (
          <div className="history-table-wrap">
            <table className="history-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Amount</th>
                  <th>Status</th>
                  <th>Attempts</th>
                  <th>Bank Account</th>
                  <th>Created At</th>
                </tr>
              </thead>
              <tbody>
                {payouts.map((payout) => (
                  <tr key={payout.id}>
                    <td>{payout.id}</td>
                    <td>{formatPaise(payout.amount_paise)}</td>
                    <td>{payout.status}</td>
                    <td>{payout.attempts}</td>
                    <td>{payout.bank_account_id}</td>
                    <td>{new Date(payout.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {payouts.length === 0 && <p className="form-message">No payouts found.</p>}
          </div>
        )}
      </div>
    </>
  );
};

export default PayoutHistory;
