# frontend-react

React + Vite frontend for the payout engine.

## Environment

Create `.env` (already added for local dev):

```bash
VITE_API_URL=http://localhost:8000/api/v1
VITE_MERCHANT_ID=1
```

For new environments, copy from `.env.example`.

## API Integration

Service layer lives in `src/services/api.js` and exposes:

- `getDashboard(merchantId)`
- `createPayout(data, idempotencyKey)`
- `getPayoutHistory(merchantId)`

Base URL is configured in `src/config/api.js` via:

```js
export const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";
```

## Run Locally

```bash
npm install
npm run dev
```

Frontend runs on `http://localhost:5173`.

## Connect to Deployed Backend

Set:

```bash
VITE_API_URL=https://<your-backend-domain>/api/v1
```

Then rebuild/restart frontend.
