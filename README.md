# ThinkPay AI - Project Structure

```
thinkpay-ai/
├── backend/
│   ├── main.py                 # FastAPI application entry point
│   ├── requirements.txt        # Python dependencies
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py          # Pydantic models for request/response
│   ├── services/
│   │   ├── __init__.py
│   │   ├── eigentrust.py       # EigenTrust algorithm for recipient trust
│   │   ├── feature_engineering.py  # Feature extraction from transactions
│   │   ├── fraud_model.py      # XGBoost scoring model
│   │   ├── cooling_intelligence.py # Friction decision logic
│   │   └── scoring.py          # Main scoring orchestration
│   ├── routes/
│   │   ├── __init__.py
│   │   └── fraud.py            # API endpoints
│   └── data/
│       ├── __init__.py
│       └── synthetic_data.py   # Synthetic data & NCRP scam patterns
│
└── frontend/
    ├── package.json
    ├── tsconfig.json
    ├── public/
    │   └── index.html
    └── src/
        ├── index.tsx
        ├── App.tsx
        ├── App.css
        ├── components/
        │   ├── TransactionForm.tsx
        │   └── ScoreDisplay.tsx
        └── services/
            └── api.ts
```

## Running the Project

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm start
```

## API Endpoints

- `GET /api/v1/health` - Health check
- `POST /api/v1/score` - Score a transaction
- `GET /api/v1/trust-scores` - Get all recipient trust scores
- `GET /api/v1/trust-score/{recipient_upi}` - Get trust for specific recipient

## Architecture Notes

- **EigenTrust**: Computes recipient-level trust using graph diffusion (Kamvar et al., 2003)
- **XGBoost**: Interpretable model for fraud scoring with feature importance tracking
- **Cooling Intelligence**: Proportionate friction (soft warning / temporary hold)
- **Data**: Synthetic + NCRP-style patterns only (disclosed limitation)
