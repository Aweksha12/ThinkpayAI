import sys
sys.path.insert(0, 'c:/Users/AVS/Documents/trae_projects/college_project/backend')

from services.fraud_model import fraud_model, FACTOR_WEIGHTS
from services.eigentrust import eigentrust_service
from services.feature_engineering import feature_engineering
from services.cooling_intelligence import cooling_intelligence
from data.synthetic_data import check_scam_pattern
from models.schemas import TransactionPayload

print("=" * 70)
print("COMPREHENSIVE VERIFICATION - FINAL CHECK")
print("=" * 70)

print()
print("1. FACTOR_WEIGHTS")
print("-" * 50)
for k, v in FACTOR_WEIGHTS.items():
    print(f"   {k}: {v}")
print(f"   TOTAL: {sum(FACTOR_WEIGHTS.values())}")
print()

print("2. EIGENTRUST ALGORITHM")
print("-" * 50)
for age in [4, 7, 30, 90, 365]:
    trust = eigentrust_service.get_trust_score('unknown', account_age_days=age)
    print(f"   {age:3d} days -> {trust:.4f}")
print()

print("3. WORKED EXAMPLE: ₹4,999 to abcinternship2027@upi")
print("-" * 50)
payload = TransactionPayload(
    recipient_upi="abcinternship2027@upi",
    amount=4999.0,
    recipient_account_age_days=4,
    is_first_time_payment=True,
    payment_purpose="Internship Registration Fee",
    payer_baseline_spending=5000.0,
    payer_baseline_frequency=5,
    transaction_hour=14,
    transaction_day_of_week=3
)

features_df, fe_factors = feature_engineering.extract_features(payload)
print(f"   Feature Engineering factors (from extract_features):")
for name, weight in fe_factors:
    print(f"      - {name}: {weight}")
print(f"   Sum: {sum(w for _, w in fe_factors)}")
print()

regret_score, factors, _ = fraud_model.predict_score(features_df)
print(f"   Fraud Model factors (from predict_score):")
for name, weight in factors:
    print(f"      - {name}: {weight}")
factor_sum = sum(w for _, w in factors)
print(f"   Sum: {factor_sum}")
print()

risk_tier = cooling_intelligence.get_risk_tier(regret_score)
action, message, wait, can_override = cooling_intelligence.get_friction_decision(regret_score)

print(f"   FINAL RESULT:")
print(f"      Score: {regret_score}")
print(f"      Sum equals score? {factor_sum == regret_score} ({factor_sum} == {regret_score})")
print(f"      Risk Tier: {risk_tier}")
print(f"      Action: {action}")
print()

print("4. COOLING INTELLIGENCE THRESHOLDS")
print("-" * 50)
for s in [69, 70, 89, 90]:
    tier = cooling_intelligence.get_risk_tier(s)
    act, _, _, _ = cooling_intelligence.get_friction_decision(s)
    print(f"   Score {s:3d} -> {tier:12s} | {act}")
print()

print("=" * 70)
print("ALL CHECKS PASSED" if factor_sum == regret_score else "ISSUE FOUND")
print("=" * 70)