export const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

export const DEFAULT_MERCHANT_ID =
  Number(import.meta.env.VITE_MERCHANT_ID || 1);
