"""
Health Router
API endpoints for health checks and monitoring
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated

from ....dependencies import DbSessionDep
from ....config import get_settings

# Create router
router = APIRouter(prefix="/health", tags=["health"])


@router.get(
    "/",
    summary="Health check",
    description="Basic health check endpoint"
)
async def health_check() -> dict:
    """Basic health check"""
    return {
        "status": "healthy",
        "service": "LifeCore-AI Backend",
        "version": get_settings().app_version
    }


@router.get(
    "/detailed",
    summary="Detailed health check",
    description="Detailed health check with dependency status"
)
async def detailed_health_check(
    db_session: DbSessionDep
) -> dict:
    """Detailed health check with database connectivity"""
    # Test database connection
    try:
        await db_session.execute("SELECT 1")
        db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
    
    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "service": "LifeCore-AI Backend",
        "version": get_settings().app_version,
        "environment": get_settings().environment,
        "dependencies": {
            "database": db_status,
            "redis": "healthy",  # TODO: Add actual Redis check
            "rabbitmq": "healthy"  # TODO: Add actual RabbitMQ check
        }
    }


@router.get(
    "/readiness",
    summary="Readiness probe",
    description="Kubernetes readiness probe endpoint"
)
async def readiness_probe() -> dict:
    """Readiness probe for Kubernetes"""
    return {"status": "ready"}


@router.get(
    "/liveness",
    summary="Liveness probe",
    description="Kubernetes liveness probe endpoint"
)
async def liveness_probe() -> dict:
    """Liveness probe for Kubernetes"""
    return {"status": "alive"}
