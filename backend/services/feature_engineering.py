import pandas as pd
import numpy as np
from typing import Dict, Tuple, List
from data.synthetic_data import check_scam_pattern, get_data
from services.eigentrust import eigentrust_service


class FeatureEngineering:
    def __init__(self):
        self.median_trust_score = 0.5

    def _auto_detect_purpose(self, recipient_upi: str, amount: float, provided_purpose: str | None) -> str:
        if provided_purpose:
            return provided_purpose

        upi_lower = recipient_upi.lower()
        detected = []

        if 'internship' in upi_lower or 'job' in upi_lower:
            detected.append("Internship/Job Registration")
        elif 'prize' in upi_lower or 'win' in upi_lower:
            detected.append("Prize/Lottery Winner")
        elif 'urgent' in upi_lower or 'emergency' in upi_lower:
            detected.append("Urgent/Emergency Payment")
        elif 'gift' in upi_lower or 'card' in upi_lower:
            detected.append("Gift Card Purchase")
        elif 'investment' in upi_lower or 'crypto' in upi_lower:
            detected.append("Investment/Crypto Transaction")
        elif amount > 10000:
            detected.append("High Value Transfer")
        else:
            detected.append("General Transfer")

        return ", ".join(detected) if detected else "General Transfer"

    def _is_round_number(self, amount: float) -> bool:
        if amount <= 0:
            return False
        round_markers = [100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000]
        return amount in round_markers

    def compute_context_signals(self, amount: float, recipient_upi: str,
                                recipient_account_age_days: int,
                                payment_purpose: str | None) -> Tuple[Dict, List]:
        signals = {}
        factors = []

        detected_purpose = self._auto_detect_purpose(recipient_upi, amount, payment_purpose)
        payment_purpose = payment_purpose or detected_purpose

        scam_risk_score, matched_patterns = check_scam_pattern(payment_purpose)
        signals['scam_pattern_score'] = scam_risk_score
        signals['matched_patterns'] = matched_patterns

        if scam_risk_score > 30:
            signals['high_urgency_language'] = True
            factors.append(("High-urgency language in purpose field", 16))
        elif scam_risk_score > 15:
            signals['medium_urgency_language'] = True
            factors.append(("Moderate concern language in purpose field", 8))

        signals['recipient_account_age_days'] = recipient_account_age_days
        if recipient_account_age_days < 7:
            signals['new_recipient_account'] = True
            factors.append(("Recipient account created {0} days ago".format(recipient_account_age_days), 27))
        elif recipient_account_age_days < 30:
            signals['recent_recipient_account'] = True
            factors.append(("Recipient account created {0} days ago".format(recipient_account_age_days), 12))

        upi_parts = recipient_upi.lower()
        suspicious_upi_patterns = ['abcinternship', 'job2027', 'prize2026', 'winprize', 'urgentpay']
        signals['suspicious_upi_pattern'] = any(pattern in upi_parts for pattern in suspicious_upi_patterns)
        if signals['suspicious_upi_pattern']:
            factors.append(("Suspicious UPI handle pattern detected", 15))

        signals['is_round_amount'] = self._is_round_number(amount)
        signals['amount_magnitude'] = amount

        if amount > 10000:
            signals['high_value_transaction'] = True
            factors.append(("High transaction amount (₹{:,.0f})".format(amount), 10))

        return signals, factors

    def compute_network_trust_signals(self, recipient_upi: str,
                                      recipient_account_age_days: int,
                                      is_first_time_payment: bool) -> Tuple[Dict, List]:
        signals = {}
        factors = []

        recipients_df, _, _ = get_data()
        matching_recipients = recipients_df[recipients_df['upi_handle'] == recipient_upi]

        if len(matching_recipients) > 0:
            recipient_id = matching_recipients.iloc[0]['recipient_id']
            trust_score = eigentrust_service.get_trust_score(recipient_id)
        else:
            trust_score = eigentrust_service.get_trust_score('unknown', recipient_account_age_days)

        signals['recipient_trust_score'] = trust_score

        trust_scores = list(eigentrust_service.recipient_trust_scores.values())
        self.median_trust_score = np.median(trust_scores) if trust_scores else 0.5

        if trust_score < self.median_trust_score:
            signals['below_median_trust'] = True
            deviation = self.median_trust_score - trust_score
            trust_contribution = min(int(deviation * 100), 15)
            factors.append(("Recipient trust score below network median", trust_contribution))

        if trust_score < 0.3:
            signals['low_trust_recipient'] = True
            factors.append(("Very low trust score ({:.2f})".format(trust_score), 20))

        if is_first_time_payment:
            factors.append(("First-time payment to this recipient", 38))

        return signals, factors

    def compute_behavioral_signals(self, amount: float,
                                   payer_baseline_spending: float,
                                   payer_baseline_frequency: int,
                                   transaction_hour: int,
                                   transaction_day_of_week: int) -> Tuple[Dict, List]:
        signals = {}
        factors = []

        spending_deviation = abs(amount - payer_baseline_spending) / (payer_baseline_spending + 1)
        signals['spending_deviation'] = spending_deviation

        if spending_deviation > 2.0:
            signals['extreme_spending_deviation'] = True
            factors.append(("Extreme deviation from payer baseline", 25))
        elif spending_deviation > 1.0:
            signals['high_spending_deviation'] = True
            factors.append(("Significant deviation from payer baseline", 15))

        signals['transaction_hour'] = transaction_hour
        unusual_hours = list(range(0, 6)) + list(range(23, 24))
        if transaction_hour in unusual_hours:
            signals['unusual_hour_transaction'] = True
            factors.append(("Transaction at unusual hour ({0}:00)".format(transaction_hour), 12))

        signals['transaction_day_of_week'] = transaction_day_of_week
        weekend_days = [5, 6]
        if transaction_day_of_week in weekend_days:
            signals['weekend_transaction'] = True

        signals['frequency_anomaly'] = False
        if payer_baseline_frequency < 2 and transaction_day_of_week in [0, 1, 2]:
            signals['frequency_anomaly'] = True
            factors.append(("Unusual transaction frequency for payer", 8))

        return signals, factors

    def extract_features(self, payload) -> Tuple[pd.DataFrame, List]:
        context_signals, context_factors = self.compute_context_signals(
            payload.amount, payload.recipient_upi,
            payload.recipient_account_age_days, payload.payment_purpose
        )

        network_signals, network_factors = self.compute_network_trust_signals(
            payload.recipient_upi, payload.recipient_account_age_days,
            payload.is_first_time_payment
        )

        behavioral_signals, behavioral_factors = self.compute_behavioral_signals(
            payload.amount, payload.payer_baseline_spending,
            payload.payer_baseline_frequency,
            payload.transaction_hour, payload.transaction_day_of_week
        )

        features = {
            'amount': payload.amount,
            'recipient_account_age_days': payload.recipient_account_age_days,
            'scam_pattern_score': context_signals.get('scam_pattern_score', 0),
            'is_round_amount': int(context_signals.get('is_round_amount', False)),
            'high_value_transaction': int(context_signals.get('high_value_transaction', False)),
            'new_recipient_account': int(context_signals.get('new_recipient_account', False)),
            'suspicious_upi_pattern': int(context_signals.get('suspicious_upi_pattern', False)),
            'recipient_trust_score': network_signals.get('recipient_trust_score', 0.5),
            'below_median_trust': int(network_signals.get('below_median_trust', False)),
            'low_trust_recipient': int(network_signals.get('low_trust_recipient', False)),
            'is_first_time_payment': int(payload.is_first_time_payment),
            'spending_deviation': behavioral_signals.get('spending_deviation', 0),
            'extreme_spending_deviation': int(behavioral_signals.get('extreme_spending_deviation', False)),
            'high_spending_deviation': int(behavioral_signals.get('high_spending_deviation', False)),
            'unusual_hour_transaction': int(behavioral_signals.get('unusual_hour_transaction', False)),
            'weekend_transaction': int(behavioral_signals.get('weekend_transaction', False)),
            'frequency_anomaly': int(behavioral_signals.get('frequency_anomaly', False)),
            'transaction_hour': payload.transaction_hour,
            'payer_baseline_spending': payload.payer_baseline_spending,
        }

        all_factors = context_factors + network_factors + behavioral_factors
        all_factors = sorted(all_factors, key=lambda x: x[1], reverse=True)

        return pd.DataFrame([features]), all_factors


feature_engineering = FeatureEngineering()
