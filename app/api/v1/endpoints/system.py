from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any
import time
import psutil
from app.core.config import settings, Settings
from app.core.logger import get_logger
from app.api.deps import get_db, get_faiss_db, get_pipeline, verify_api_key

router = APIRouter()
logger = get_logger("SystemAPI")

START_TIME = time.time()

@router.get("/health")
async def health_check():
    """Monitor system health."""
    # Check FAISS
    faiss_status = False
    try:
        from app.api.deps import get_faiss_db
        db = get_faiss_db()
        faiss_status = db.index.ntotal >= 0
    except:
        faiss_status = False

    # Check Pipeline/Models
    model_status = False
    try:
        from app.api.deps import get_pipeline
        pipeline = get_pipeline()
        model_status = pipeline.detector is not None
    except:
        model_status = False

    return {
        "status": "healthy" if faiss_status and model_status else "degraded",
        "uptime": int(time.time() - START_TIME),
        "cpu_usage": psutil.cpu_percent(),
        "memory_usage": psutil.virtual_memory().percent,
        "models_loaded": model_status,
        "faiss_loaded": faiss_status,
        "faiss_count": get_faiss_db().index.ntotal if faiss_status else 0
    }

@router.get("/config")
async def get_system_config():
    """Get current runtime configuration."""
    return settings.model_dump()

@router.put("/config")
async def update_system_config(new_config: Dict[str, Any]):
    """Update system configuration in real-time and save to disk."""
    try:
        # Update in-memory settings
        settings._deep_update(settings, new_config)
        
        # Save to config.yaml
        if settings.save_config_yaml():
            logger.info("System configuration updated and saved.")
            return {"status": "SUCCESS", "message": "Configuration updated and saved."}
        else:
            return {"status": "PARTIAL_SUCCESS", "message": "Updated in memory but failed to save to disk."}
    except Exception as e:
        logger.error(f"Failed to update config: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def get_system_stats(
    db = Depends(get_db)
):
    """Get usage statistics."""
    cursor = db.get_cursor()
    
    # Total check-ins
    cursor.execute("SELECT COUNT(*) FROM checkin_logs WHERE type = 'checkin'")
    total_checkin = cursor.fetchone()[0]
    
    # Successful check-ins
    cursor.execute("SELECT COUNT(*) FROM checkin_logs WHERE type = 'checkin' AND status = 'SUCCESS'")
    success_checkin = cursor.fetchone()[0]
    
    # Failed check-ins (Unrecognized or Failed)
    cursor.execute("SELECT COUNT(*) FROM checkin_logs WHERE type = 'checkin' AND status IN ('FAILED', 'UNRECOGNIZED')")
    failed_checkin = cursor.fetchone()[0]
    
    # Total employees
    cursor.execute("SELECT COUNT(*) FROM employees")
    total_employees = cursor.fetchone()[0]
    
    return {
        "total_checkin": total_checkin,
        "success_checkin": success_checkin,
        "failed_checkin": failed_checkin,
        "success_rate": round(success_checkin / total_checkin, 2) if total_checkin > 0 else 0,
        "total_employees": total_employees
    }
