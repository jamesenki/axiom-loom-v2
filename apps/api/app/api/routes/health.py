"""
Health check endpoints
"""
from fastapi import APIRouter, status
from datetime import datetime
import structlog

logger = structlog.get_logger()
router = APIRouter()


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "api",
    }


@router.get("/health/ready", status_code=status.HTTP_200_OK)
async def readiness_check():
    """Readiness check - ensures dependencies are available"""
    # TODO: Add checks for database, redis, temporal
    checks = {
        "database": "healthy",  # placeholder
        "redis": "healthy",     # placeholder
        "temporal": "healthy",  # placeholder
    }

    all_healthy = all(status == "healthy" for status in checks.values())

    return {
        "status": "ready" if all_healthy else "not_ready",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": checks,
    }


@router.get("/health/live", status_code=status.HTTP_200_OK)
async def liveness_check():
    """Liveness check - basic API responsiveness"""
    return {
        "status": "alive",
        "timestamp": datetime.utcnow().isoformat(),
    }
