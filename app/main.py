import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
import sys
import asyncio

# Add root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.logger import get_logger
from app.api.v1.api_router import api_router
from app.core.exceptions import AIBackendException
from app.api.deps import get_employee_repo, get_matcher

logger = get_logger("AI-BE")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    logger.info("AI Backend Service starting up...")
    
    # Rebuild FAISS index from SQLite on startup to ensure consistency
    try:
        emp_repo = get_employee_repo()
        matcher = get_matcher()
        
        # Use to_thread for CPU-heavy rebuild
        all_embeddings = await asyncio.to_thread(emp_repo.get_all_embeddings)
        if all_embeddings:
            await asyncio.to_thread(matcher.rebuild_index, all_embeddings)
            logger.info(f"FAISS index synchronized with SQLite ({len(all_embeddings)} embeddings loaded).")
        else:
            logger.info("No embeddings found in SQLite. FAISS index initialized empty.")
    except Exception as e:
        logger.error(f"Failed to synchronize FAISS index on startup: {e}")

    yield
    # Shutdown logic
    logger.info("AI Backend Service shutting down...")

app = FastAPI(
    title="Internal Face Checkin AI-BE",
    description="Backend AI Service for Face Recognition and Check-in",
    version="1.0.0",
    lifespan=lifespan
)

# Exception Handlers
@app.exception_handler(AIBackendException)
async def ai_backend_exception_handler(request: Request, exc: AIBackendException):
    logger.error(f"AI Backend Error: {exc.message} | Path: {request.url.path}")
    content = {"status": "FAILED", "reason": exc.message}
    if exc.detail:
        content["detail"] = exc.detail
    return JSONResponse(
        status_code=exc.status_code,
        content=content,
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled Exception: {str(exc)} | Path: {request.url.path}")
    return JSONResponse(
        status_code=500,
        content={"status": "FAILED", "reason": "Internal Server Error"},
    )

# Configure CORS
origins = [
    "http://localhost:3000",
    "http://localhost:5173",  # Vite default
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include V1 API
app.include_router(api_router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
