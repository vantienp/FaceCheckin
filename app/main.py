import uvicorn
from fastapi import FastAPI
from contextlib import asynccontextmanager
import os
import sys

# Add root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.logger import get_logger
from app.api.v1.api_router import api_router
from app.api.deps import get_http_client

logger = get_logger("AI-BE")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    logger.info("AI Backend Service starting up...")
    yield
    # Shutdown logic
    logger.info("AI Backend Service shutting down...")
    http_client = get_http_client()
    await http_client.aclose()
    logger.info("HTTP Client closed.")

app = FastAPI(
    title="Internal Face Checkin AI-BE",
    description="Backend AI Service for Face Recognition and Check-in",
    version="1.0.0",
    lifespan=lifespan
)

# Include V1 API
app.include_router(api_router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
