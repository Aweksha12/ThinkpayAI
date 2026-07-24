import numpy as np
import pandas as pd
import xgboost as xgb
from typing import List, Tuple
import os


FACTOR_WEIGHTS = {
    'is_first_time_payment': 38,
'new_recipient_account': 27,
'scam_pattern_high': 18,
'low_trust_recipient': 20,
'suspicious_upi_pattern': 15,
}


class FraudScoringModel:
    def __init__(self):
        self.model = None
        self.feature_names = [
            'amount', 'recipient_account_age_days', 'scam_pattern_score',
            'is_round_amount', 'high_value_transaction', 'new_recipient_account',
            'suspicious_upi_pattern', 'recipient_trust_score', 'below_median_trust',
            'low_trust_recipient', 'is_first_time_payment', 'spending_deviation',
            'extreme_spending_deviation', 'high_spending_deviation',
            'unusual_hour_transaction', 'weekend_transaction', 'frequency_anomaly',
            'transaction_hour', 'payer_baseline_spending'
        ]
        self._initialize_model()

    def _initialize_model(self):
        if os.path.exists('backend/services/fraud_model.json'):
            self.model = xgb.XGBClassifier()
            self.model.load_model('backend/services/fraud_model.json')
        else:
            self.model = self._create_default_model()

    def _create_default_model(self):
        model = xgb.XGBClassifier(
            objective='binary:logistic',
            max_depth=5,
            learning_rate=0.1,
            n_estimators=100,
            min_child_weight=3,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_alpha=0.1,
            reg_lambda=1.0,
            random_state=42,
            eval_metric='logloss'
        )

        X_train, y_train = self._generate_synthetic_training_data(1000)
        model.fit(X_train, y_train)

        return model

    def _generate_synthetic_training_data(self, n_samples: int) -> Tuple[pd.DataFrame, pd.Series]:
        np.random.seed(42)

        data = {
            'amount': np.random.lognormal(8, 1.5, n_samples),
            'recipient_account_age_days': np.random.exponential(200, n_samples).clip(1, 730),
            'scam_pattern_score': np.random.beta(2, 5, n_samples) * 50,
            'is_round_amount': np.random.binomial(1, 0.3, n_samples),
            'high_value_transaction': np.random.binomial(1, 0.15, n_samples),
            'new_recipient_account': np.random.binomial(1, 0.2, n_samples),
            'suspicious_upi_pattern': np.random.binomial(1, 0.1, n_samples),
            'recipient_trust_score': np.random.beta(2, 2, n_samples),
            'below_median_trust': np.random.binomial(1, 0.4, n_samples),
            'low_trust_recipient': np.random.binomial(1, 0.15, n_samples),
            'is_first_time_payment': np.random.binomial(1, 0.3, n_samples),
            'spending_deviation': np.random.exponential(0.8, n_samples).clip(0, 5),
            'extreme_spending_deviation': np.random.binomial(1, 0.1, n_samples),
            'high_spending_deviation': np.random.binomial(1, 0.2, n_samples),
            'unusual_hour_transaction': np.random.binomial(1, 0.1, n_samples),
            'weekend_transaction': np.random.binomial(1, 0.25, n_samples),
            'frequency_anomaly': np.random.binomial(1, 0.1, n_samples),
            'transaction_hour': np.random.randint(0, 24, n_samples),
            'payer_baseline_spending': np.random.lognormal(8, 1.2, n_samples)
        }

        X = pd.DataFrame(data, columns=self.feature_names)

        risk_score = (
            X['scam_pattern_score'] * 0.8 +
            (30 - X['recipient_account_age_days'].clip(0, 30)) * 0.5 +
            X['suspicious_upi_pattern'] * 25 +
            (0.5 - X['recipient_trust_score']) * 40 +
            X['is_first_time_payment'] * 15 +
            X['spending_deviation'] * 10 +
            X['extreme_spending_deviation'] * 20 +
            X['high_spending_deviation'] * 12 +
            X['unusual_hour_transaction'] * 8 +
            X['low_trust_recipient'] * 18
        )

        y = (risk_score > 50).astype(int)

        return X, y

    def predict_score(self, features_df: pd.DataFrame) -> Tuple[int, List[Tuple[str, int]], dict]:
        factors = []

        if features_df['is_first_time_payment'].values[0] == 1:
            factors.append(('First-time payment to this recipient', FACTOR_WEIGHTS['is_first_time_payment']))

        if features_df['new_recipient_account'].values[0] == 1:
            age = int(features_df['recipient_account_age_days'].values[0])
            factors.append((f'Recipient account created {age} days ago', FACTOR_WEIGHTS['new_recipient_account']))

        scam_score = int(features_df['scam_pattern_score'].values[0])
        if scam_score > 30:
            factors.append(('High-urgency language in purpose field', FACTOR_WEIGHTS['scam_pattern_high']))
        elif scam_score > 15:
            factors.append(('Moderate concern language in purpose field', FACTOR_WEIGHTS['moderate_concern_language']))

        low_trust_fired = features_df['low_trust_recipient'].values[0] == 1
        if low_trust_fired:
            factors.append(('Very low trust recipient', FACTOR_WEIGHTS['low_trust_recipient']))
        elif features_df['below_median_trust'].values[0] == 1:
            factors.append(('Recipient trust score below network median', FACTOR_WEIGHTS['below_median_trust']))

        if features_df['suspicious_upi_pattern'].values[0] == 1:
            factors.append(('Suspicious UPI handle pattern detected', FACTOR_WEIGHTS['suspicious_upi_pattern']))

        if features_df['high_value_transaction'].values[0] == 1:
            amount = float(features_df['amount'].values[0])
            factors.append((f'High transaction amount (₹{amount:,.0f})', FACTOR_WEIGHTS['high_value_transaction']))

        if features_df['unusual_hour_transaction'].values[0] == 1:
            hour = int(features_df['transaction_hour'].values[0])
            factors.append((f'Transaction at unusual hour ({hour}:00)', FACTOR_WEIGHTS['unusual_hour_transaction']))

        total_score = sum(score for _, score in factors)
        total_score = min(100, max(0, total_score))

        feature_importances = {
            name: float(imp)
            for name, imp in zip(self.feature_names, self.model.feature_importances_)
        }

        return total_score, factors, feature_importances

    def get_feature_importance(self) -> List[Tuple[str, float]]:
        importance = self.model.feature_importances_
        return sorted(
            [(name, float(imp)) for name, imp in zip(self.feature_names, importance)],
            key=lambda x: x[1],
            reverse=True
        )


fraud_model = FraudScoringModel()
