import sys
sys.path.insert(0, 'c:/Users/AVS/Documents/trae_projects/college_project/backend')

from data.synthetic_data import get_data, check_scam_pattern
from services.eigentrust import eigentrust_service

print("=" * 60)
print("TEST 1: Scam Pattern Check")
print("=" * 60)
score, patterns = check_scam_pattern('Internship Registration Fee')
print(f'Scam pattern score for "Internship Registration Fee": {score}')
print(f'Matched patterns: {patterns}')
print()

print("=" * 60)
print("TEST 2: Check if abcinternship2027@upi exists in database")
print("=" * 60)
recipients, payers, transactions = get_data()
print(f'Total recipients in database: {len(recipients)}')
matching = recipients[recipients['upi_handle'].str.contains('abcinternship', case=False, na=False)]
print(f'Recipients with "abcinternship" in UPI: {len(matching)}')
if len(matching) > 0:
    print(matching[['recipient_id', 'upi_handle', 'account_age_days']].head(10))
else:
    print("  (abcinternship2027@upi NOT found - will use fallback trust)")
print()

print("=" * 60)
print("TEST 3: EigenTrust Algorithm Tests")
print("=" * 60)

# Test with different account ages
for age in [4, 7, 30, 90, 365]:
    trust = eigentrust_service.get_trust_score('unknown', account_age_days=age)
    print(f'EigenTrust for unknown recipient ({age} days old): {trust:.4f}')

print()
print("=" * 60)
print("TEST 4: Existing recipient trust scores")
print("=" * 60)
# Check some existing recipients
for idx in [0, 1, 2]:
    row = recipients.iloc[idx]
    rid = row['recipient_id']
    trust = eigentrust_service.get_trust_score(rid)
    print(f'{rid} ({row["upi_handle"]}): trust={trust:.4f}, age={row["account_age_days"]} days')

print()
print("=" * 60)
print("TEST 5: Feature Engineering Signals")
print("=" * 60)
from services.feature_engineering import feature_engineering
from models.schemas import TransactionPayload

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
print(f"Extracted factors from feature_engineering:")
for name, weight in factors:
    print(f"  - {name}: {weight}")
print(f"Sum of factors: {sum(w for _, w in factors)}")
print()

print("Features DataFrame:")
for col in features_df.columns:
    val = features_df[col].values[0]
    print(f"  {col}: {val}")