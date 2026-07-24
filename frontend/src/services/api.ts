const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

export interface TransactionPayload {
  amount: number;
  recipient_upi: string;
  recipient_account_age_days?: number;
  payment_purpose?: string;
  payer_id?: string;
  payer_baseline_spending?: number;
  payer_baseline_frequency?: number;
  transaction_hour?: number;
  transaction_day_of_week?: number;
  is_first_time_payment?: boolean;
}

export interface ContributingFactor {
  factor: string;
  contribution: number;
  category: string;
}

export interface FrictionDecision {
  action: string;
  message: string;
  wait_minutes: number | null;
  can_override: boolean;
}

export interface ScoringResponse {
  regret_score: number;
  risk_tier: string;
  contributing_factors: ContributingFactor[];
  friction_decision: FrictionDecision;
  recipient_trust_score: number;
  context_signals: Record<string, any>;
  behavioral_signals: Record<string, any>;
  timestamp: string;
}

export const submitTransaction = async (payload: TransactionPayload): Promise<ScoringResponse> => {
  const url = `${API_BASE_URL}/score`;
  console.log("=== API SUBMITTRANSACTION ===");
  console.log("Full URL:", url);
  console.log("Payload:", JSON.stringify(payload, null, 2));
  const response = await fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    console.error("API Error:", response.status, response.statusText);
    throw new Error(`API error: ${response.status}`);
  }

  const data = await response.json();
  console.log("API Response:", JSON.stringify(data, null, 2));
  return data;
};

export const checkHealth = async (): Promise<{ status: string; version: string }> => {
  const url = `${API_BASE_URL}/health`;
  console.log("=== API CHECKHEALTH ===");
  console.log("Full URL:", url);
  const response = await fetch(url);
  console.log("Health response status:", response.status);
  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }
  return response.json();
};
