import random
import pandas as pd
from datetime import datetime, timedelta

NCRP_SCAM_PATTERNS = {
    "urgent_action": [
        "immediately", "urgent", "emergency", "right now", "asap",
        "within 24 hours", "before deadline", "time sensitive", "act now",
        "limited time", "hurry", "don't delay", "instant", "immediately required"
    ],
    "money_prizes": [
        "lottery", "winner", "prize", "congratulations", "won", "selected",
        "reward", "cash prize", "gift card", "you have won", "claim now"
    ],
    "authority_impersonation": [
        "bank", "police", "cbi", "income tax", "tax department", "government",
        "officer", "authority", "customs", "enforcement", "kYC", "verify account",
        "suspended", "compliance", "mandate"
    ],
    "employment_scam": [
        "job offer", "internship", "work from home", "data entry", " Typing job",
        "registration fee", "processing fee", "joining fee", "training",
        "job interview", "candidates selected", "appointment letter"
    ],
    "relationship_sc": [
        "friend", "family", "relative", "accident", "hospital", "emergency fund",
        "help urgently", "money transferred", " stranded", "nigerian prince",
        "inheritance", "million dollars"
    ],
    "tech_support_scam": [
        "microsoft", "google", "apple", "amazon", "paytm", "phonepe", "gpay",
        "technical support", "computer slow", "virus", "hacked", "security alert",
        "suspended account", "unusual activity"
    ],
    "investment_fraud": [
        "double your money", "high returns", "guaranteed profit", "bitcoin",
        "cryptocurrency", "trading platform", "forex", "stock tips", "insider trading",
        "risk free", "zero loss", "portfolio management"
    ]
}


HIGH_RISK_KEYWORDS = {
    "registration fee": 15,
    "processing fee": 12,
    "joining fee": 15,
    "internship": 18,
    "job offer": 22,
    "urgent": 20,
    "prize": 25,
    "winner": 22,
    "lottery": 28,
    "bank account": 20,
    "suspended": 18,
    "verify": 15,
    "kyc": 15,
    "urgent request": 22,
    "act now": 20,
    "limited time": 18,
    "double": 25,
    "guaranteed": 22,
    "bitcoin": 25,
    "cryptocurrency": 25,
    "work from home": 18,
    "data entry": 20,
    "typing job": 20,
    "friend in trouble": 25,
    "family emergency": 25,
}


def generate_synthetic_recipients(n=100):
    recipients = []
    base_date = datetime.utcnow() - timedelta(days=365)

    for i in range(n):
        account_age_days = random.randint(1, 730)
        is_suspicious = random.random() < 0.15

        recipient = {
            "recipient_id": f"rec_{i:04d}",
            "upi_handle": f"user{i}@upi" if not is_suspicious else f"abcinternship{i}@upi",
            "account_age_days": account_age_days,
            "is_verified": random.random() < 0.7,
            "has_flag_history": is_suspicious or random.random() < 0.05,
            "total_transactions_received": random.randint(0, 500) if not is_suspicious else random.randint(0, 10),
            "payout_count": random.randint(0, 100) if not is_suspicious else random.randint(0, 5),
            "trust_score": random.uniform(0.3, 0.95) if not is_suspicious else random.uniform(0.05, 0.3)
        }
        recipients.append(recipient)

    return pd.DataFrame(recipients)


def generate_synthetic_payers(n=50):
    payers = []

    for i in range(n):
        payer = {
            "payer_id": f"payer_{i:04d}",
            "baseline_spending": random.uniform(500, 10000),
            "baseline_frequency": random.randint(1, 20),
            "is_merchant": random.random() < 0.2,
            "account_age_days": random.randint(30, 730),
            "has_disputes": random.random() < 0.1
        }
        payers.append(payer)

    return pd.DataFrame(payers)


def generate_transaction_history(recipients_df, payers_df, n_transactions=1000):
    transactions = []
    base_date = datetime.utcnow() - timedelta(days=180)

    for _ in range(n_transactions):
        payer = payers_df.sample(1).iloc[0]
        recipient = recipients_df.sample(1).iloc[0]

        is_suspicious = recipient["has_flag_history"] or random.random() < 0.05
        amount = random.uniform(50, 50000) if is_suspicious else random.uniform(50, payer["baseline_spending"] * 2)

        transaction = {
            "transaction_id": f"tx_{random.randint(100000, 999999)}",
            "payer_id": payer["payer_id"],
            "recipient_id": recipient["recipient_id"],
            "amount": round(amount, 2),
            "timestamp": base_date + timedelta(days=random.randint(0, 180)),
            "is_flagged": is_suspicious,
            "success": not is_suspicious or random.random() < 0.7
        }
        transactions.append(transaction)

    return pd.DataFrame(transactions)


RECIPIENTS_DF = None
PAYERS_DF = None
TRANSACTIONS_DF = None


def get_data():
    global RECIPIENTS_DF, PAYERS_DF, TRANSACTIONS_DF

    if RECIPIENTS_DF is None:
        RECIPIENTS_DF = generate_synthetic_recipients(100)
        PAYERS_DF = generate_synthetic_payers(50)
        TRANSACTIONS_DF = generate_transaction_history(RECIPIENTS_DF, PAYERS_DF, 1000)

    return RECIPIENTS_DF, PAYERS_DF, TRANSACTIONS_DF


def check_scam_pattern(purpose_text: str):
    purpose_lower = purpose_text.lower()
    matched_patterns = {}
    total_risk = 0

    for category, keywords in NCRP_SCAM_PATTERNS.items():
        matches = [kw for kw in keywords if kw in purpose_lower]
        if matches:
            matched_patterns[category] = matches
            base_risk = len(matches) * 8
            total_risk += base_risk

    for keyword, risk_score in HIGH_RISK_KEYWORDS.items():
        if keyword in purpose_lower:
            total_risk += risk_score

    return min(total_risk, 50), matched_patterns
