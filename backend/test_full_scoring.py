import sys
sys.path.insert(0, 'c:/Users/AVS/Documents/trae_projects/college_project/backend')

from data.synthetic_data import get_data, check_scam_pattern
from services.eigentrust import eigentrust_service
from services.feature_engineering import feature_engineering
from services.fraud_model import fraud_model
from services.cooling_intelligence import cooling_intelligence
from models.schemas import TransactionPayload

print("=" * 70)
print("FULL END-TO-END TEST: Worked Example")
print("=" * 70)
print("Transaction: ₹4,999 to abcinternship2027@upi")
print("Purpose: Internship Registration Fee")
print("Account Age: 4 days")
print("=" * 70)

print()
print("STEP 1: Check scam pattern for 'Internship Registration Fee'")
print("-" * 50)
score, patterns = check_scam_pattern('Internship Registration Fee')
print(f"Scam pattern score: {score}")
print(f"Matched patterns: {patterns}")
print()

print("STEP 2: Check if abcinternship2027@upi exists in database")
print("-" * 50)
recipients, payers, transactions = get_data()
matching = recipients[recipients['upi_handle'] == 'abcinternship2027@upi']
print(f"Found exact match: {len(matching) > 0}")
if len(matching) == 0:
    matching = recipients[recipients['upi_handle'].str.contains('abcinternship', case=False, na=False)]
    print(f"Suspicious recipients in DB: {len(matching)}")
    print("(abcinternship2027@upi NOT found - will use fallback trust)")
print()

print("STEP 3: EigenTrust for 4-day-old account (after fix)")
print("-" * 50)
trust = eigentrust_service.get_trust_score('unknown', account_age_days=4)
print(f"Trust score for 4-day-old account: {trust:.4f}")
print(f"Is low_trust_recipient? (< 0.3): {trust < 0.3}")
print(f"Is below_median_trust? (< median ~0.5): {trust < 0.5}")
print()

print("STEP 4: Feature Engineering signals")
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

features_df, factors = feature_engineering.extract_features(payload)
print("Feature Engineering factors:")
for name, weight in factors:
    print(f"  {name}: {weight}")
print(f"Sum of FE factors: {sum(w for _, w in factors)}")
print()

print("Feature values:")
print(f"  is_first_time_payment: {features_df['is_first_time_payment'].values[0]}")
print(f"  new_recipient_account: {features_df['new_recipient_account'].values[0]}")
print(f"  recipient_account_age_days: {features_df['recipient_account_age_days'].values[0]}")
print(f"  scam_pattern_score: {features_df['scam_pattern_score'].values[0]}")
print(f"  suspicious_upi_pattern: {features_df['suspicious_upi_pattern'].values[0]}")
print(f"  recipient_trust_score: {features_df['recipient_trust_score'].values[0]:.4f}")
print(f"  below_median_trust: {features_df['below_median_trust'].values[0]}")
print(f"  low_trust_recipient: {features_df['low_trust_recipient'].values[0]}")
print()

print("STEP 5: Fraud Model scoring (AFTER FIX)")
print("-" * 50)
regret_score, model_factors, feature_importances = fraud_model.predict_score(features_df)
print("Fraud Model factors:")
for name, weight in model_factors:
    print(f"  {name}: {weight}")
factor_sum = sum(w for _, w in model_factors)
print(f"Sum of factors: {factor_sum}")
print(f"REGRET SCORE: {regret_score}")
print()

print("STEP 6: Cooling Intelligence decision")
print("-" * 50)
risk_tier = cooling_intelligence.get_risk_tier(regret_score)
action, message, wait_minutes, can_override = cooling_intelligence.get_friction_decision(regret_score)
print(f"Risk tier: {risk_tier}")
print(f"Friction action: {action}")
print(f"Wait minutes: {wait_minutes}")
print(f"Can override: {can_override}")
print()

print("=" * 70)
print("VERIFICATION CHECKS")
print("=" * 70)
print(f"1. Do factors sum exactly to score? {factor_sum == regret_score}")
print(f"2. Score >= 90 (Temporary Hold)? {regret_score >= 90}")
print(f"3. Cooling action is TEMPORARY HOLD? {action == 'TEMPORARY HOLD'}")
print()

if factor_sum != regret_score:
    print("WARNING: Factors do not sum to score!")
else:
    print("SUCCESS: Factors sum exactly to score!")