from fastapi import APIRouter, HTTPException
from models.schemas import TransactionPayload, ScoringResponse, HealthResponse
from services.scoring import scoring_service
from services.eigentrust import eigentrust_service
import asyncio

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="healthy", version="1.0.0")


@router.post("/score", response_model=ScoringResponse)
async def score_transaction(payload: TransactionPayload):
    try:
        print("=" * 80)
        print("RECEIVED /score REQUEST")
        print(f"Received payload: {payload.model_dump_json(indent=2)}")
        result = await scoring_service.score_transaction(payload)
        print(f"Returning result:")
        print(f"  Regret score: {result.regret_score}")
        print(f"  Risk tier: {result.risk_tier}")
        print(f"  Friction action: {result.friction_decision.action}")
        print("=" * 80)
        return result
    except Exception as e:
        import traceback
        print(f"ERROR in /score endpoint: {type(e)}: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trust-scores")
async def get_trust_scores():
    try:
        scores = eigentrust_service.compute_all_recipient_trust()
        return {"recipient_trust_scores": scores, "count": len(scores)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trust-score/{recipient_upi}")
async def get_recipient_trust(recipient_upi: str):
    try:
        from data.synthetic_data import get_data
        recipients_df, _, _ = get_data()
        matching = recipients_df[recipients_df['upi_handle'] == recipient_upi]

        if len(matching) == 0:
            return {"upi_handle": recipient_upi, "trust_score": 0.3, "note": "New recipient, default trust assigned"}

        recipient_id = matching.iloc[0]['recipient_id']
        trust_score = eigentrust_service.get_trust_score(recipient_id)

        return {
            "upi_handle": recipient_upi,
            "recipient_id": recipient_id,
            "trust_score": trust_score,
            "account_age_days": int(matching.iloc[0]['account_age_days']),
            "is_verified": bool(matching.iloc[0]['is_verified']),
            "has_flag_history": bool(matching.iloc[0]['has_flag_history'])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
