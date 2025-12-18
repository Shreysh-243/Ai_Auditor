// src/lib/api.ts

const BACKEND_URL = "http://127.0.0.1:8000";

export async function runAudit(payload: {
  model_name: string;
  provider: string;
}) {
  const response = await fetch(`${BACKEND_URL}/audit/run`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error("Audit failed");
  }

  return response.json();
}
