from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.fraud import router as fraud_router
from contextlib import asynccontextmanager
import warnings
warnings.filterwarnings("ignore")


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("ThinkPay AI API starting up...")
    from services.eigentrust import eigentrust_service
    print("Initializing trust graph...")
    eigentrust_service._initialize_graph()
    eigentrust_service.compute_all_recipient_trust()
    print("Trust graph initialized with {0} recipients".format(
        len(eigentrust_service.recipient_trust_scores)
    ))
    yield
    print("ThinkPay AI API shutting down...")


app = FastAPI(
    title="ThinkPay AI",
    description="Explainable fraud-risk scoring system for zero-history digital payments",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(fraud_router, prefix="/api/v1", tags=["fraud-scoring"])


@app.get("/")
async def root():
    return {
        "name": "ThinkPay AI",
        "description": "Explainable fraud-risk scoring system for APP fraud detection",
        "version": "1.0.0",
        "documentation": "/docs",
        "disclaimer": "This system uses synthetic data only. Real production deployment would require PSP/NPCI-level data integration."
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
