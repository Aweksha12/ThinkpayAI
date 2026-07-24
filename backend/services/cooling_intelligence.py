from typing import Tuple


class CoolingIntelligence:
    SOFT_WARNING_THRESHOLD = 50
    TEMPORARY_HOLD_THRESHOLD = 70

    SOFT_WARNING_WAIT_MINUTES = 5
    HIGH_RISK_WAIT_MINUTES = 15

    @staticmethod
    def get_friction_decision(regret_score: int) -> Tuple[str, str, int | None, bool]:
        if regret_score >= CoolingIntelligence.TEMPORARY_HOLD_THRESHOLD:
            return (
                "TEMPORARY HOLD",
                "This transaction has been temporarily held for review. You can override this decision after {0} minutes.".format(
                    CoolingIntelligence.HIGH_RISK_WAIT_MINUTES
                ),
                CoolingIntelligence.HIGH_RISK_WAIT_MINUTES,
                True
            )
        elif regret_score >= CoolingIntelligence.SOFT_WARNING_THRESHOLD:
            return (
                "SOFT WARNING",
                "This transaction carries elevated risk. Please review the contributing factors carefully before proceeding.",
                CoolingIntelligence.SOFT_WARNING_WAIT_MINUTES,
                False
            )
        else:
            return (
                "NO FRICTION",
                "No additional friction required for this transaction.",
                None,
                False
            )

    @staticmethod
    def get_risk_tier(regret_score: int) -> str:
        if regret_score >= 70:
            return "HIGH RISK"
        elif regret_score >= 40:
            return "MEDIUM RISK"
        else:
            return "LOW RISK"
        


cooling_intelligence = CoolingIntelligence()
