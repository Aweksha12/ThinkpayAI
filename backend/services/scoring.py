import pandas as pd
from models.schemas import (
    TransactionPayload, ScoringResponse, ContributingFactor,
    FrictionDecision
)
from services.feature_engineering import feature_engineering
from services.fraud_model import fraud_model
from services.cooling_intelligence import cooling_intelligence
from services.eigentrust import eigentrust_service


class ScoringService:
    def __init__(self):
        self.feature_eng = feature_engineering
        self.model = fraud_model
        self.cooling = cooling_intelligence

    async def score_transaction(self, payload: TransactionPayload) -> ScoringResponse:
        features_df, extracted_factors = self.feature_eng.extract_features(payload)

        regret_score, model_factor_scores, feature_importances = self.model.predict_score(features_df)

        risk_tier = self.cooling.get_risk_tier(regret_score)
        friction_action, friction_message, wait_minutes, can_override = self.cooling.get_friction_decision(regret_score)

        final_factors = self._build_contributing_factors(
            regret_score, model_factor_scores, features_df
        )

        context_signals = {
            'scam_pattern_score': int(features_df['scam_pattern_score'].values[0]),
            'is_round_amount': bool(features_df['is_round_amount'].values[0]),
            'high_value_transaction': bool(features_df['high_value_transaction'].values[0]),
            'new_recipient_account': bool(features_df['new_recipient_account'].values[0]),
            'suspicious_upi_pattern': bool(features_df['suspicious_upi_pattern'].values[0]),
        }

        behavioral_signals = {
            'spending_deviation': float(features_df['spending_deviation'].values[0]),
            'extreme_spending_deviation': bool(features_df['extreme_spending_deviation'].values[0]),
            'high_spending_deviation': bool(features_df['high_spending_deviation'].values[0]),
            'unusual_hour_transaction': bool(features_df['unusual_hour_transaction'].values[0]),
            'weekend_transaction': bool(features_df['weekend_transaction'].values[0]),
        }

        recipient_trust = float(features_df['recipient_trust_score'].values[0])

        return ScoringResponse(
            regret_score=regret_score,
            risk_tier=risk_tier,
            contributing_factors=final_factors,
            friction_decision=FrictionDecision(
                action=friction_action,
                message=friction_message,
                wait_minutes=wait_minutes,
                can_override=can_override
            ),
            recipient_trust_score=recipient_trust,
            context_signals=context_signals,
            behavioral_signals=behavioral_signals
        )

    def _build_contributing_factors(self, regret_score: int,
                                     model_factor_scores: list,
                                     features_df: pd.DataFrame) -> list:
        factors_dict = dict(model_factor_scores)

        final_factors = [
            ContributingFactor(
                factor=name,
                contribution=contrib,
                category=self._categorize_factor(name)
            )
            for name, contrib in sorted(factors_dict.items(), key=lambda x: x[1], reverse=True)
        ]

        return final_factors

    def _categorize_factor(self, factor_name: str) -> str:
        factor_lower = factor_name.lower()
        if any(word in factor_lower for word in ['trust', 'median', 'account age', 'recipient']):
            return "Network Trust"
        elif any(word in factor_lower for word in ['first-time', 'payment', 'spending', 'baseline']):
            return "Behavioral"
        elif any(word in factor_lower for word in ['language', 'purpose', 'scam', 'pattern', 'urgent']):
            return "Context Intelligence"
        else:
            return "Other"


scoring_service = ScoringService()
