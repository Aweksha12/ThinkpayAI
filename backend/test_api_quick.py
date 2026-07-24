import requests
import json

API_URL = "http://localhost:8000/api/v1/score"

payloads = [
    {
        "name": "HIGH RISK - abcinternship",
        "payload": {
            "amount": 4999,
            "recipient_upi": "abcinternship2027@upi",
            "recipient_account_age_days": 4,
            "payment_purpose": "Internship Registration Fee",
            "payer_id": "payer_default",
            "payer_baseline_spending": 5000,
            "payer_baseline_frequency": 5,
            "transaction_hour": 14,
            "transaction_day_of_week": 3,
            "is_first_time_payment": True
        }
    },
    {
        "name": "MINIMAL RISK - legitvendor",
        "payload": {
            "amount": 500,
            "recipient_upi": "legitvendor@upi",
            "recipient_account_age_days": 365,
            "payment_purpose": "Groceries",
            "payer_id": "payer_default",
            "payer_baseline_spending": 5000,
            "payer_baseline_frequency": 5,
            "transaction_hour": 14,
            "transaction_day_of_week": 2,
            "is_first_time_payment": False
        }
    }
]

for test in payloads:
    print(f"\n{'='*60}")
    print(f"TEST: {test['name']}")
    print(f"{'='*60}")
    print(f"Payload: {json.dumps(test['payload'], indent=2)}")
    try:
        resp = requests.post(API_URL, json=test['payload'], timeout=10)
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            print(f"Regret Score: {data['regret_score']}")
            print(f"Risk Tier: {data['risk_tier']}")
            print(f"Friction Action: {data['friction_decision']['action']}")
        else:
            print(f"Error: {resp.text}")
    except Exception as e:
        print(f"EXCEPTION: {e}")
