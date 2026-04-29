import { useState } from "react";
import Navbar from "../components/Navbar";
import { DEFAULT_MERCHANT_ID } from "../config/api";
import { createPayout } from "../services/api";

const PayoutRequest = () => {
  const [merchantId, setMerchantId] = useState(DEFAULT_MERCHANT_ID);
  const [bankAccountId, setBankAccountId] = useState(1);
  const [amount, setAmount] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const toIdempotencyKey = () =>
    typeof crypto !== "undefined" && crypto.randomUUID
      ? crypto.randomUUID()
      : `${Date.now()}-${Math.random().toString(16).slice(2)}`;

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (loading) return;
    setMessage("");
    setError("");
    setLoading(true);

    try {
      const amountInInr = Number(String(amount).trim());
      if (!Number.isFinite(amountInInr) || amountInInr <= 0) {
        throw new Error("Please enter a valid amount.");
      }
      const amount_paise = Math.round(amountInInr * 100);

      const response = await createPayout(
        {
          merchant_id: Number(merchantId),
          bank_account_id: Number(bankAccountId),
          amount_paise,
        },
        toIdempotencyKey(),
      );
      setMessage(
        `Payout accepted. Payout ID: ${response?.payout?.payout_id ?? "N/A"} (${response?.payout?.status ?? "pending"})`,
      );
      setAmount("");
    } catch (err) {
      setError(err.message || "Payout request failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Navbar title="Payout Request" />
      <div className="card">
        <form onSubmit={handleSubmit} className="payout-form">
          <label>
            Merchant ID
            <input
              type="number"
              min="1"
              value={merchantId}
              onChange={(event) => setMerchantId(event.target.value)}
              required
            />
          </label>
          <label>
            Bank Account ID
            <input
              type="number"
              min="1"
              value={bankAccountId}
              onChange={(event) => setBankAccountId(event.target.value)}
              required
            />
          </label>
          <label>
            Amount (INR)
            <input
              type="number"
              min="1"
              step="0.01"
              value={amount}
              onChange={(event) => setAmount(event.target.value)}
              placeholder="e.g. 60.00"
              required
            />
          </label>
          <button type="submit" disabled={loading}>
            {loading ? "Submitting..." : "Request Payout"}
          </button>
        </form>

        {message && <p className="form-message success">{message}</p>}
        {error && <p className="form-message error">{error}</p>}
      </div>
    </>
  );
};

export default PayoutRequest;
