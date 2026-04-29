import { API_BASE_URL } from "../config/api";

const DEFAULT_HEADERS = {
  "Content-Type": "application/json",
};

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      ...DEFAULT_HEADERS,
      ...(options.headers || {}),
    },
  });

  const contentType = response.headers.get("content-type") || "";
  const body = contentType.includes("application/json")
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    const errorMessage =
      typeof body === "object" && body !== null
        ? body.error || body.detail || "Request failed"
        : "Request failed";

    throw new Error(errorMessage);
  }

  return body;
}

export function getDashboard(merchantId) {
  return request(`/dashboard/${merchantId}/`, {
    method: "GET",
  });
}

export function createPayout(data, idempotencyKey) {
  return request(`/payouts/`, {
    method: "POST",
    headers: {
      "Idempotency-Key": idempotencyKey,
    },
    body: JSON.stringify(data),
  });
}

export function getPayoutHistory(merchantId) {
  return request(`/payouts/history/${merchantId}/`, {
    method: "GET",
  });
}
