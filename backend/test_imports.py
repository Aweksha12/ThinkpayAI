print("Testing imports...")
try:
    from fastapi import FastAPI
    print("OK FastAPI imported successfully")
except Exception as e:
    print("FAIL FastAPI import failed:", e)
    import traceback
    traceback.print_exc()

try:
    from fastapi.middleware.cors import CORSMiddleware
    print("OK CORSMiddleware imported successfully")
except Exception as e:
    print("FAIL CORSMiddleware import failed:", e)
    import traceback
    traceback.print_exc()

try:
    from routes.fraud import router as fraud_router
    print("OK Fraud router imported successfully")
except Exception as e:
    print("FAIL Fraud router import failed:", e)
    import traceback
    traceback.print_exc()

try:
    from services.eigentrust import eigentrust_service
    print("OK Eigentrust service imported successfully")
except Exception as e:
    print("FAIL Eigentrust service import failed:", e)
    import traceback
    traceback.print_exc()
