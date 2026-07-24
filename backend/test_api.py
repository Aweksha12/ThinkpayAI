import requests
import json

url = "http://localhost:8001/api/v1/score"
payload = {
    "recipient_upi": "abcinternship2027@upi",
    "amount": 4999,
    "recipient_account_age_days": 4,
    "is_first_time_payment": True,
    "payment_purpose": "Internship Registration Fee",
    "payer_baseline_spending": 5000,
    "payer_baseline_frequency": 5,
    "transaction_hour": 14,
    "transaction_day_of_week": 3
}

try:
    response = requests.post(url, json=payload)
    print(f"Status code: {response.status_code}")
    print()
    data = response.json()
    print(json.dumps(data, indent=2))

    print()
    print("=" * 60)
    print("VERIFICATION")
    print("=" * 60)
    print(f"Regret Score: {data['regret_score']}")
    print(f"Risk Tier: {data['risk_tier']}")
    print(f"Friction Action: {data['friction_decision']['action']}")
    print()
    print("Contributing Factors:")
    for factor in data['contributing_factors']:
        print(f"  - {factor['factor']}: {factor['contribution']}")

    factor_sum = sum(f['contribution'] for f in data['contributing_factors'])
    print()
    print(f"Sum of displayed factors: {factor_sum}")
    print(f"Does sum equal score? {factor_sum == data['regret_score']}")

except Exception as e:
    print(f"Error: {e}")